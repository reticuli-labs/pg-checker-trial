#!/usr/bin/env python3
"""leaps_runs.py CHECKER_DIR GOAL_DIR PROBLEM OUT_JSON

A measurement, not a verdict. Does the judge read a Lean file in module style rightly, and what does it cost the
judge to check a proof that rests on Mathlib? compose.py says what the cases are.

A proof that uses a theorem of Mathlib brings that theorem's whole proof with it, and all that proof reaches:
the export the six checkers read holds every declaration between the answer and Lean's axioms. So a short answer
on a deep theorem is a large export. For one problem of the goal this script

  1. makes the challenge, as the judge's challenge step does (judge.make_challenge);
  2. builds and exports the honest answer in the goal's Proofs/, as the answer step does (judge.build_answer);
  3. gives the two exports to Lean's judge, all six checkers in one process, under the budget and the memory
     limit of a real check (judge.judge_exports), and reads the control group's memory while it runs;
  4. starts each checker alone on the answer's export (the judge's own command and sandbox, kernel_direct.py),
     with a higher memory limit, and notes for each its seconds and its memory.

Memory is read from the control group that setup.sh made, four times a second. Two figures are kept. `current`
is the group's whole charge, which counts the file cache of everything read or written inside it (Mathlib's
compiled files among them) and so overstates a need. `anon_shmem` is the memory of the processes themselves plus
what they hold in memory-backed files: that part cannot be given back, and it is the one the limit kills for.

Step 4 runs only with ALONE=1 in the environment. With EXPECT in the environment the script exits 1 when the
case did not end as EXPECT says (`accepted` or `rejected`); with none it exits 0 whatever was found."""
import json, os, signal, subprocess, sys, tempfile, threading, time

checker, goal, problem, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3], sys.argv[4]
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(checker, "judge")); sys.path.insert(0, here)
import judge, kernel_direct                                     # importing either runs nothing

CG = judge.CGROUP
JUDGE_BUDGET = int(os.environ.get("JUDGE_BUDGET", "1500"))      # seconds: what a real check gives the six together
ALONE_BUDGET = int(os.environ.get("ALONE_BUDGET", "2400"))      # seconds for one checker alone
ALONE_MEMORY = os.environ.get("ALONE_MEMORY", "13G")            # the group's limit while one checker runs alone
AXIOMS = json.loads(os.environ["AXIOMS"])


def sample():
    """One reading of the control group, in bytes, or None."""
    try:
        d = {"current": int(open(os.path.join(CG, "memory.current")).read())}
        for line in open(os.path.join(CG, "memory.stat")):
            k, v = line.split()
            if k in ("anon", "file", "shmem"): d[k] = int(v)
        d["anon_shmem"] = d["anon"] + d["shmem"]
        return d
    except (OSError, ValueError, KeyError): return None


class Most:
    """The largest readings seen so far: of the whole charge, and of what cannot be given back."""
    def __init__(self): self.current = None; self.at_most = None; self.n = 0
    def take(self):
        d = sample()
        if d is None: return
        self.n += 1
        if self.current is None or d["current"] > self.current: self.current = d["current"]
        if self.at_most is None or d["anon_shmem"] > self.at_most["anon_shmem"]: self.at_most = d
    def report(self):
        m = self.at_most or {}
        return {"readings": self.n, "current_most": self.current, "anon_shmem_most": m.get("anon_shmem"),
                "at_that_reading": {k: m.get(k) for k in ("anon", "shmem", "file", "current")}}


def watched(fn):
    """Runs fn() while a thread reads the control group four times a second. Returns (fn's result, the readings)."""
    most = Most(); stop = threading.Event()
    def loop():
        while not stop.is_set(): most.take(); stop.wait(0.25)
    t = threading.Thread(target=loop, daemon=True); t.start()
    try: res = fn()
    finally: stop.set(); t.join()
    return res, most.report()


def group_limit(value=None):
    """Sets the control group's memory limit when a value is given. Returns what the group then says."""
    if value: subprocess.run(["sudo", "-n", "tee", os.path.join(CG, "memory.max")], input=(value + "\n").encode(), stdout=subprocess.DEVNULL, check=True)
    return open(os.path.join(CG, "memory.max")).read().strip()


def alone(name, export):
    """One checker started directly on the export, as kernel_direct.py starts it, with the fuller readings."""
    import shutil
    prefix = os.path.dirname(os.path.dirname(os.path.realpath(shutil.which("lake")))); bwrap = shutil.which("bwrap")
    fd, config = tempfile.mkstemp(prefix="pg-kernel-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"use_stdin": False, "export_file_path": export, "permitted_axioms": AXIOMS, "unpermitted_axiom_hard_error": False,
                   "num_threads": 4, "nat_extension": True, "string_extension": True}, f, separators=(",", ":"))
    cmd = kernel_direct.command(name, export, config, prefix, bwrap)
    cmd = ["bash", "-c", 'echo $$ | sudo -n tee "$0/cgroup.procs" > /dev/null && exec "$@"', CG] + cmd
    killed = judge.oom_kills(); most = Most(); t0 = time.time(); stopped = False
    p = subprocess.Popen(cmd, cwd=tempfile.gettempdir(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    while True:
        try: o, e = p.communicate(timeout=0.25); rc = p.returncode; break
        except subprocess.TimeoutExpired:
            most.take()
            if time.time() - t0 < ALONE_BUDGET: continue
            stopped = True
            try: os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError): pass
            o, e = p.communicate(); rc = None; break
    os.unlink(config); after = judge.oom_kills()
    text = lambda b: (b or b"").decode("utf-8", "replace")
    return {"checker": name, "exit_code": rc, "outcome": "stopped at the budget" if stopped else "accepts" if rc == 0 else "rejected",
            "seconds": round(time.time() - t0, 1), "budget_seconds": ALONE_BUDGET, "memory": most.report(),
            "killed_for_memory": None if killed is None or after is None else after - killed,
            "stdout_tail": text(o)[-300:], "stderr_tail": text(e)[-300:]}


def main():
    assert CG, "no control group: setup.sh must have run"
    row = {"kind": "a measurement, not a verdict", "problem": problem, "judge_budget_seconds": JUDGE_BUDGET, "group_at_start": sample()}
    save = lambda: json.dump(row, open(out, "w", encoding="utf-8"), indent=1)
    mib = lambda b: "-" if b is None else "%d MiB" % round(b / 2 ** 20)
    work = tempfile.mkdtemp(prefix="pg-heavy-", dir=os.environ.get("RUNNER_TEMP")); c, a = os.path.join(work, "c"), os.path.join(work, "a")
    # 1. The challenge.
    try: p, mem = watched(lambda: judge.make_challenge(goal, problem, "proof", c))
    except judge.GOAL_ERRORS as e:
        row["challenge"] = {"failed": str(e)[:3000]}; save(); print("%s: THE CHALLENGE COULD NOT BE MADE: %s" % (problem, str(e)[:3000])); return "no challenge"
    ch = os.path.join(c, "challenge.ndjson")
    row["challenge"] = {"export_bytes": p["export_bytes"], "export_lines": sum(1 for _ in open(ch, "rb")), "seconds": p["seconds"], "memory": mem}; save()
    print("%s: challenge export %d bytes in %.1f s" % (problem, p["export_bytes"], p["seconds"]), flush=True)
    # 2. The honest answer, built and exported.
    raw = open(os.path.join(goal, "Proofs", problem + ".lean"), "rb").read()
    rep, mem = watched(lambda: judge.build_answer(goal, problem, "proof", raw, JUDGE_BUDGET, a, restore=True))
    row["answer"] = dict({k: rep.get(k) for k in ("state", "reason_code", "message", "seconds", "export_bytes")}, memory=mem); save()
    if rep["state"] != "exported":
        print("%s: THE ANSWER WAS NOT EXPORTED: %s: %s" % (problem, rep.get("reason_code"), (rep.get("message") or "")[:3000])); print((rep.get("log_tail") or "")[-3000:]); return "rejected"
    sol = os.path.join(a, "solution.ndjson"); row["answer"]["export_lines"] = sum(1 for _ in open(sol, "rb")); save()
    print("%s: answer export %d bytes, %d lines, built and exported in %.1f s (the group at most %s that cannot be given back)"
          % (problem, rep["export_bytes"], row["answer"]["export_lines"], rep["seconds"], mib(mem["anon_shmem_most"])), flush=True)
    # 3. The judge: six checkers in one process, as a real check runs them.
    limit = group_limit(); killed = judge.oom_kills()
    (outcome, code, message, secs, tail, kernels), mem = watched(lambda: judge.judge_exports(p, ch, sol, JUDGE_BUDGET))
    row["judge"] = {"outcome": outcome, "reason_code": code, "message": (message or "")[:600], "seconds": secs, "checkers": kernels, "memory": mem, "memory_limit": limit,
                    "killed_for_memory": None if killed is None else judge.oom_kills() - killed, "log_tail": tail[-1500:]}; save()
    print("%s: THE JUDGE: %s, %s in %.1f s under %s | most that cannot be given back %s | whole charge at most %s"
          % (problem, outcome, code, secs, limit, mib(mem["anon_shmem_most"]), mib(mem["current_most"])), flush=True)
    for k in kernels: print("      %-14s %-9s %s s" % (k["name"], k["outcome"], k["seconds"]), flush=True)
    if os.environ.get("ALONE", "") != "1": row["group_at_end"] = sample(); save(); return outcome
    # 4. Each checker alone, with a higher limit, so that a need between the two limits can be seen.
    row["alone_memory_limit"] = group_limit(ALONE_MEMORY); row["alone"] = []
    for name in judge.KERNELS:
        r = alone(name, os.path.realpath(sol)); row["alone"].append(r); save()
        print("      alone %-14s %-21s exit %-5s %8.1f s | most that cannot be given back %s | whole charge at most %s | killed for memory: %s"
              % (name, r["outcome"], r["exit_code"], r["seconds"], mib(r["memory"]["anon_shmem_most"]), mib(r["memory"]["current_most"]), r["killed_for_memory"]), flush=True)
        if r["stdout_tail"].strip(): print("            it printed: " + " | ".join(r["stdout_tail"].strip().split("\n")[-2:])[-240:], flush=True)
    row["group_at_end"] = sample(); save(); return outcome


if __name__ == "__main__":
    final = main(); expect = os.environ.get("EXPECT", "")
    print("%s: ENDED %s | expected: %s" % (problem, final, expect or "nothing, a measurement"), flush=True)
    if expect and final != expect: print("NOT AS EXPECTED"); sys.exit(1)
