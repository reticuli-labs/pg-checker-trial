#!/usr/bin/env python3
"""compiled_runs.py CHECKER_DIR GOAL_DIR OUT_JSON

A measurement, not a verdict. What does it cost to check a given code by a compiled checker whose soundness
Lean's kernel has read, in place of letting the kernel compute every product?

The goal's library holds a checker (`EACodes.accepts`) and the proof that what it accepts is a code
(`EACodes.accepts_sound`). This script

  1. builds the library (so the kernel reads that proof) and the program `eacheck`, inside the judge's sandbox;
  2. runs the program, inside the same sandbox, on certificates of twelve, sixteen, twenty and twenty-four
     operators (4,095 to 16,777,215 products), and on three controls that must be refused: a claim of distance six
     for the code of distance five, a certificate with one operator spoiled, and a certificate one operator short.

For each run it keeps the program's exit code, what it printed, the seconds it took and the most memory it held
(the resident set of the program itself, read by the small wrapper that starts it inside the sandbox). The build's
memory is read from the control group that setup.sh made, as heavy_runs.py reads it.

Exits 1 when a build failed or a run did not end as this file expects, and 0 otherwise. The report says what happened."""
import json, os, sys, threading, time

checker, goal, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
sys.path.insert(0, os.path.join(checker, "judge"))
import judge                                                    # importing it runs nothing

CG = judge.CGROUP
# file, n, k, d, the exit code expected
CASES = [("ops12.txt", 12, 6, 5, 0), ("ops12.txt", 12, 6, 6, 1), ("ops12_spoiled.txt", 12, 6, 5, 1), ("ops12_short.txt", 12, 6, 5, 1),
         ("ops16.txt", 14, 8, 1, 0), ("ops20.txt", 16, 10, 1, 0), ("ops24.txt", 18, 12, 1, 0)]
WRAP = ("import resource, subprocess, sys, time\n"
        "t = time.time(); r = subprocess.run(sys.argv[1:])\n"
        "print('WRAP %d %.3f' % (resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, time.time() - t), file=sys.stderr)\n"
        "sys.exit(r.returncode if r.returncode >= 0 else 128 - r.returncode)\n")


def sample():
    try:
        d = {"current": int(open(os.path.join(CG, "memory.current")).read())}
        for line in open(os.path.join(CG, "memory.stat")):
            k, v = line.split()
            if k in ("anon", "file", "shmem"): d[k] = int(v)
        d["anon_shmem"] = d["anon"] + d["shmem"]
        return d
    except (OSError, ValueError, KeyError): return None


def watched(fn):
    """Runs fn() while a thread reads the control group four times a second. Returns (fn's result, the most seen)."""
    most = {"readings": 0, "current_most": None, "anon_shmem_most": None}; stop = threading.Event()
    def loop():
        while not stop.is_set():
            d = sample()
            if d:
                most["readings"] += 1
                if most["current_most"] is None or d["current"] > most["current_most"]: most["current_most"] = d["current"]
                if most["anon_shmem_most"] is None or d["anon_shmem"] > most["anon_shmem_most"]: most["anon_shmem_most"] = d["anon_shmem"]
            stop.wait(0.25)
    t = threading.Thread(target=loop, daemon=True); t.start()
    try: res = fn()
    finally: stop.set(); t.join()
    return res, most


def main():
    assert CG, "no control group: setup.sh must have run"
    row = {"kind": "a measurement, not a verdict", "runs": []}; bad = 0
    save = lambda: json.dump(row, open(out, "w", encoding="utf-8"), indent=1)
    mib = lambda b: "-" if b is None else "%d MiB" % round(b / 2 ** 20)
    # 1. The library, with the proof that the checker is sound, and the program.
    for what, cmd in (("the library, with the soundness proof", ["lake", "build", "EACodes"]), ("the program", ["lake", "build", "eacheck"])):
        t0 = time.time(); (rc, o, e, _), mem = watched(lambda: judge.in_sandbox(cmd, goal, 1500))
        row.setdefault("builds", []).append({"what": what, "exit_code": rc, "seconds": round(time.time() - t0, 1), "memory": mem, "log_tail": (o + e)[-3000:]}); save()
        print("BUILD %s: exit %s in %.1f s | most that cannot be given back %s" % (what, rc, time.time() - t0, mib(mem["anon_shmem_most"])), flush=True)
        if rc != 0:
            print((o + e)[-6000:]); sys.exit(1)
    exe = os.path.join(goal, ".lake", "build", "bin", "eacheck")
    row["program_bytes"] = os.path.getsize(exe); save()
    # 2. The runs.
    for f, n, k, d, want in CASES:
        cert = os.path.join(goal, "certificates", f)
        t0 = time.time(); (rc, o, e, _), mem = watched(lambda: judge.in_sandbox(["python3", "-c", WRAP, exe, str(n), str(k), str(d), cert], goal, 1500))
        wrap = [l for l in e.split("\n") if l.startswith("WRAP ")]
        rss_kb, secs = (int(wrap[-1].split()[1]), float(wrap[-1].split()[2])) if wrap else (None, None)
        r = {"certificate": f, "bytes": os.path.getsize(cert), "n": n, "k": k, "d": d, "products": 2 ** (2 * k) - 1, "exit_code": rc, "expected_exit_code": want,
             "as_expected": rc == want, "printed": o.strip()[-300:], "seconds_program": secs, "seconds_with_sandbox": round(time.time() - t0, 3),
             "resident_most_kb": rss_kb, "group": mem, "stderr_tail": "\n".join(l for l in e.split("\n") if not l.startswith("WRAP "))[-300:]}
        row["runs"].append(r); save(); bad += rc != want
        print("RUN %-18s n=%-2d k=%-2d d=%d | %10d products | exit %s (expected %s) | %s s | resident at most %s kB | %s"
              % (f, n, k, d, r["products"], rc, want, secs, rss_kb, o.strip()[-120:]), flush=True)
    row["all_as_expected"] = bad == 0; save()
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
