#!/usr/bin/env python3
"""sidebyside.py PLAN_JSON CHALLENGE_EXPORT SOLUTION_EXPORT OUT_JSON

A measurement, and no verdict of Proving Ground. It runs Lean's own judge, `lake comparator`, on two exports in
several ways and times every checker:

  one     one run with --paranoid: the six checkers one after another, as Proving Ground's judge runs them today
  three   three runs at once, none with --paranoid. Each names its checkers in `external_kernels` of its
          configuration, by the very commands that lake's own list of bundled checkers gives them
          (Lake/CLI/Check.lean, `bundledKernels`), and Lean's own kernel runs last in every run, as lake has it
  four    four runs at once, made the same way
  one     once more at the end, to see how much two runs of the same thing differ on this machine

Each way runs in a control group of its own with the judge's limits (memory 10G, no swap, 4096 processes), and that
group's memory.peak is read when the way is done. A last short run names a theorem that does not exist and must be
turned away: it shows that this script reads a refusal as a refusal.

Meant for a GitHub-hosted machine that is thrown away, after the checker's judge/setup.sh: it uses sudo."""
import json, os, shutil, subprocess, sys, tempfile, threading, time

plan_file, CH, SOL, OUT = sys.argv[1:5]
P = json.load(open(plan_file, encoding="utf-8")); CH, SOL = os.path.abspath(CH), os.path.abspath(SOL)
BIN = os.path.dirname(os.path.realpath(shutil.which("lake")))
exe = lambda n: os.path.join(BIN, n)
CMDS = {"Lean paranoid": [exe("leanchecker-paranoid"), "--silent", "--from-export"], "lean4lean": [exe("lean4lean"), "--import"],
        "nanoda": [exe("nanoda_bin")], "con-leche": [exe("con-leche")], "con-ron": [exe("con-ron")]}
for c in CMDS.values(): assert os.path.exists(c[0]), c[0]
SIX = ["Lean paranoid", "lean4lean", "nanoda", "con-leche", "con-ron", "Lean default"]
WAYS = [("one", [None]),
        ("three", [["con-leche"], ["Lean paranoid", "lean4lean"], ["nanoda", "con-ron"]]),
        ("four", [["con-leche"], ["Lean paranoid"], ["lean4lean"], ["nanoda", "con-ron"]]),
        ("one again", [None])]
BUDGET = 3000   # twice the judge's: this measures, it does not judge


def group(name):
    cg = "/sys/fs/cgroup/pg-side-" + name.replace(" ", "-")
    subprocess.run(["sudo", "mkdir", "-p", cg], check=True)
    for f, v in (("memory.max", "10G"), ("pids.max", "4096"), ("memory.swap.max", "0")):
        subprocess.run(["sudo", "tee", os.path.join(cg, f)], input=v + "\n", text=True, stdout=subprocess.DEVNULL, check=(f != "memory.swap.max"))
    return cg


def one_run(kernels, cg, theorem, res, t0):
    """One run of `lake comparator` on the two exports, in an empty directory of its own. `kernels` None is
    --paranoid; a list names those checkers in the configuration and leaves --paranoid out."""
    work = tempfile.mkdtemp(prefix="pg-side-"); cfg = os.path.join(work, "cfg.json"); empty = os.path.join(work, "empty"); os.mkdir(empty)
    c = {"challenge_module": P["challenge_module"], "solution_module": P["solution_module"], "theorem_names": [theorem], "permitted_axioms": P["axioms"]}
    if kernels is not None: c["external_kernels"] = {k: CMDS[k] for k in kernels}
    json.dump(c, open(cfg, "w", encoding="utf-8"))
    cmd = ["lake", "comparator"] + (["--paranoid"] if kernels is None else []) + ["--config", cfg, "--challenge-from-export", CH, "--solution-from-export", SOL]
    cmd = ["bash", "-c", 'echo $$ | sudo -n tee "$0/cgroup.procs" > /dev/null && exec "$@"', cg] + cmd
    out, err = os.path.join(work, "out"), os.path.join(work, "err"); seen, lines = 0, []
    start = time.time()
    with open(out, "wb") as fo, open(err, "wb") as fe:
        p = subprocess.Popen(cmd, cwd=empty, stdout=fo, stderr=fe, stdin=subprocess.DEVNULL)
        while True:
            rc = p.poll(); data = open(out, "rb").read(); now = time.time()
            whole = data[:data.rfind(b"\n") + 1] if rc is None else data
            for l in whole[seen:].decode("utf-8", "replace").split("\n"):
                if l.strip(): lines.append((round(now - t0, 1), l.rstrip("\r")))
            seen = len(whole)
            if rc is not None: break
            if now - start > BUDGET: p.kill(); p.wait(); rc = None; break
            time.sleep(0.2)
    took = round(time.time() - start, 1); errs = open(err, "rb").read().decode("utf-8", "replace")
    rows = []
    for k in SIX:
        a = next((t for t, l in lines if l == "Running %s kernel on solution" % k), None)
        b = next(((t, "accepted") for t, l in lines if l == "%s kernel accepts the solution" % k), None) or next(((t, "rejected") for t, l in lines if l == "%s kernel rejected the solution" % k), None)
        if a is not None: rows.append({"name": k, "from": round(a, 1), "outcome": b[1] if b else None, "seconds": round(b[0] - a, 1) if b else None})
    shutil.rmtree(work, ignore_errors=True)
    res.append({"kernels": "--paranoid" if kernels is None else kernels, "exit": rc, "seconds": took, "from": round(start - t0, 1), "checkers": rows,
                "lines": [l for _, l in lines][:40], "stderr_tail": errs[-1500:]})


result = {"problem": P.get("problem"), "theorem": P["theorem"], "challenge_bytes": os.path.getsize(CH), "solution_bytes": os.path.getsize(SOL),
          "cpus": os.cpu_count(), "lean_bin": BIN, "ways": []}
print("exports: challenge %d bytes, solution %d bytes; %d processors" % (result["challenge_bytes"], result["solution_bytes"], result["cpus"]), flush=True)
for name, runs in WAYS:
    cg = group(name); res = []; t0 = time.time()
    ts = [threading.Thread(target=one_run, args=(k, cg, P["theorem"], res, t0)) for k in runs]
    for t in ts: t.start()
    for t in ts: t.join()
    wall = round(time.time() - t0, 1); peak = int(open(os.path.join(cg, "memory.peak")).read().strip())
    oom = next((int(l.split()[1]) for l in open(os.path.join(cg, "memory.events")) if l.startswith("oom_kill ")), None)
    ok = all(r["exit"] == 0 for r in res)
    result["ways"].append({"way": name, "wall_seconds": wall, "memory_peak_bytes": peak, "oom_kills": oom, "all_accept": ok, "runs": sorted(res, key=lambda r: str(r["kernels"]))})
    print("\n== %s: wall %.1f s, memory peak %.2f GiB, oom kills %s, every run accepted: %s" % (name, wall, peak / 2 ** 30, oom, ok), flush=True)
    for r in sorted(res, key=lambda r: str(r["kernels"])):
        print("   run %-40s exit %s in %7.1f s | %s" % (r["kernels"], r["exit"], r["seconds"], ", ".join("%s %s %s" % (c["name"], c["outcome"], c["seconds"]) for c in r["checkers"])), flush=True)
        if r["exit"] != 0: print("      stderr:", r["stderr_tail"][-600:].replace("\n", " | "), flush=True)
# The control: a theorem that does not exist must be turned away.
cg = group("control"); res = []; one_run(["nanoda"], cg, P["theorem"] + "_no_such_theorem", res, time.time())
result["control"] = res[0]; print("\n== control (a theorem that does not exist): exit %s | %s" % (res[0]["exit"], res[0]["stderr_tail"][:300].replace("\n", " | ")), flush=True)
json.dump(result, open(OUT, "w", encoding="utf-8"), indent=1)
one = [w for w in result["ways"] if w["way"].startswith("one")]; best = min(w["wall_seconds"] for w in result["ways"] if not w["way"].startswith("one"))
print("\none run takes %s s; the best way side by side takes %.1f s: a factor of %.2f" % (" and ".join(str(w["wall_seconds"]) for w in one), best, min(w["wall_seconds"] for w in one) / best))
good = all(w["all_accept"] for w in result["ways"]) and res[0]["exit"] == 1
print("ALL AS EXPECTED" if good else "NOT AS EXPECTED"); sys.exit(0 if good else 1)
