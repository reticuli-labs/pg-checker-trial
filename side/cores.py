#!/usr/bin/env python3
"""cores.py PLAN_JSON CHALLENGE_EXPORT SOLUTION_EXPORT OUT_JSON

A measurement, and no verdict of Proving Ground. The first measurement here (sidebyside.py) found that Lean's six
checkers, run in several runs of `lake comparator` at once on a hosted machine with four processors, each take two
to four times as long as alone, so that side by side gains almost nothing. This one asks why:

  machine  a plain piece of work (hashing, and sorting a large list) run as 1, 2, 3 and 4 processes at once:
           how much work the machine's four processors do together, with no Lean in it
  one      one run with --paranoid, as Proving Ground's judge runs it today. For every checker: seconds on the clock,
           processor seconds used (from the control group's cpu.stat), and the most threads seen at once
  two      two runs at once: lean4lean in one, the other four in the other; the same figures

Every run of `lake comparator` sits in a control group of its own, under one for the way with the judge's limits
(memory 10G, no swap, 4096 processes). A last short run names a theorem that does not exist and must be turned away.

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
WAYS = [("one", [None]), ("two", [["lean4lean"], ["Lean paranoid", "nanoda", "con-leche", "con-ron"]])]
BUDGET = 3000   # twice the judge's: this measures, it does not judge

HASH = "import time, hashlib\nt = time.time(); b = b'x' * 65536; h = hashlib.sha256()\nfor i in range(40000): h.update(b)\nprint(time.time() - t)"
SORT = "import time, random\nrandom.seed(1); a = [random.random() for _ in range(2000000)]\nt = time.time()\nfor i in range(5): sorted(a)\nprint(time.time() - t)"


def machine(code, n):
    ps = [subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True) for _ in range(n)]
    return [round(float(p.communicate()[0]), 2) for p in ps]


def group(name):
    cg = "/sys/fs/cgroup/pg-cores-" + name.replace(" ", "-")
    subprocess.run(["sudo", "mkdir", "-p", cg], check=True)
    for f, v in (("memory.max", "10G"), ("pids.max", "4096"), ("memory.swap.max", "0")):
        subprocess.run(["sudo", "tee", os.path.join(cg, f)], input=v + "\n", text=True, stdout=subprocess.DEVNULL, check=(f != "memory.swap.max"))
    return cg


def used(cg):
    """Processor seconds this control group has used so far."""
    for l in open(os.path.join(cg, "cpu.stat")):
        if l.startswith("usage_usec "): return int(l.split()[1]) / 1e6
    raise SystemExit("no usage_usec in " + cg)


def threads(cg):
    n = 0
    try: pids = open(os.path.join(cg, "cgroup.procs")).read().split()
    except OSError: return 0
    for pid in pids:
        try:
            for l in open("/proc/%s/status" % pid):
                if l.startswith("Threads:"): n += int(l.split()[1]); break
        except OSError: pass
    return n


def one_run(i, kernels, way_cg, theorem, res, t0):
    """One run of `lake comparator` on the two exports, in an empty directory and a control group of its own."""
    cg = os.path.join(way_cg, "run%d" % i); subprocess.run(["sudo", "mkdir", "-p", cg], check=True)
    work = tempfile.mkdtemp(prefix="pg-cores-"); cfg = os.path.join(work, "cfg.json"); empty = os.path.join(work, "empty"); os.mkdir(empty)
    c = {"challenge_module": P["challenge_module"], "solution_module": P["solution_module"], "theorem_names": [theorem], "permitted_axioms": P["axioms"]}
    if kernels is not None: c["external_kernels"] = {k: CMDS[k] for k in kernels}
    json.dump(c, open(cfg, "w", encoding="utf-8"))
    cmd = ["lake", "comparator"] + (["--paranoid"] if kernels is None else []) + ["--config", cfg, "--challenge-from-export", CH, "--solution-from-export", SOL]
    cmd = ["bash", "-c", 'echo $$ | sudo -n tee "$0/cgroup.procs" > /dev/null && exec "$@"', cg] + cmd
    out, err = os.path.join(work, "out"), os.path.join(work, "err"); seen, lines, samples = 0, [], []
    start = time.time()
    with open(out, "wb") as fo, open(err, "wb") as fe:
        p = subprocess.Popen(cmd, cwd=empty, stdout=fo, stderr=fe, stdin=subprocess.DEVNULL)
        while True:
            rc = p.poll(); data = open(out, "rb").read(); now = time.time(); cpu = used(cg)
            samples.append((now - t0, threads(cg)))
            whole = data[:data.rfind(b"\n") + 1] if rc is None else data
            for l in whole[seen:].decode("utf-8", "replace").split("\n"):
                if l.strip(): lines.append((now - t0, cpu, l.rstrip("\r")))
            seen = len(whole)
            if rc is not None: break
            if now - start > BUDGET: p.kill(); p.wait(); rc = None; break
            time.sleep(0.2)
    took = round(time.time() - start, 1); errs = open(err, "rb").read().decode("utf-8", "replace")
    rows = []
    for k in SIX:
        a = next(((t, u) for t, u, l in lines if l == "Running %s kernel on solution" % k), None)
        b = next(((t, u, "accepted") for t, u, l in lines if l == "%s kernel accepts the solution" % k), None) or next(((t, u, "rejected") for t, u, l in lines if l == "%s kernel rejected the solution" % k), None)
        if a is None: continue
        row = {"name": k, "from": round(a[0], 1), "outcome": b[2] if b else None, "seconds": None, "cpu_seconds": None, "cores": None, "threads_most": None}
        if b:
            sec = b[0] - a[0]; cpu = b[1] - a[1]
            row.update(seconds=round(sec, 1), cpu_seconds=round(cpu, 1), cores=round(cpu / sec, 2) if sec > 0 else None,
                       threads_most=max([n for t, n in samples if a[0] <= t <= b[0]] or [0]))
        rows.append(row)
    shutil.rmtree(work, ignore_errors=True)
    res.append({"kernels": "--paranoid" if kernels is None else kernels, "exit": rc, "seconds": took, "cpu_seconds": round(used(cg), 1), "from": round(start - t0, 1),
                "checkers": rows, "lines": [l for _, _, l in lines][:40], "stderr_tail": errs[-1500:]})


result = {"problem": P.get("problem"), "theorem": P["theorem"], "challenge_bytes": os.path.getsize(CH), "solution_bytes": os.path.getsize(SOL),
          "cpus": os.cpu_count(), "lean_bin": BIN, "machine": {}, "ways": []}
print("exports: challenge %d bytes, solution %d bytes; %d processors" % (result["challenge_bytes"], result["solution_bytes"], result["cpus"]), flush=True)
print("\n== machine: the same plain work as 1, 2, 3, 4 processes at once (seconds each takes)", flush=True)
for name, code in (("hash", HASH), ("sort", SORT)):
    result["machine"][name] = {}
    for n in (1, 2, 3, 4):
        ts = machine(code, n); result["machine"][name][str(n)] = ts
        print("   %-5s %d at once: %s" % (name, n, ts), flush=True)
    one = result["machine"][name]["1"][0]
    print("   %-5s work done by 4 at once, against 1 alone: x %.2f" % (name, 4 * one / (sum(result["machine"][name]["4"]) / 4)), flush=True)
for name, runs in WAYS:
    cg = group(name); res = []; t0 = time.time()
    ts = [threading.Thread(target=one_run, args=(i, k, cg, P["theorem"], res, t0)) for i, k in enumerate(runs)]
    for t in ts: t.start()
    for t in ts: t.join()
    wall = round(time.time() - t0, 1); peak = int(open(os.path.join(cg, "memory.peak")).read().strip())
    oom = next((int(l.split()[1]) for l in open(os.path.join(cg, "memory.events")) if l.startswith("oom_kill ")), None)
    ok = all(r["exit"] == 0 for r in res); cpu = round(sum(r["cpu_seconds"] for r in res), 1)
    result["ways"].append({"way": name, "wall_seconds": wall, "cpu_seconds": cpu, "memory_peak_bytes": peak, "oom_kills": oom, "all_accept": ok, "runs": sorted(res, key=lambda r: str(r["kernels"]))})
    print("\n== %s: wall %.1f s, processor seconds %.1f (%.2f processors on average), memory peak %.2f GiB, oom kills %s, every run accepted: %s"
          % (name, wall, cpu, cpu / wall, peak / 2 ** 30, oom, ok), flush=True)
    for r in sorted(res, key=lambda r: str(r["kernels"])):
        print("   run %s: exit %s in %.1f s, processor seconds %.1f" % (r["kernels"], r["exit"], r["seconds"], r["cpu_seconds"]), flush=True)
        for c in r["checkers"]:
            print("      %-14s %-8s %7s s on the clock, %7s processor s, %5s processors, most threads %s" % (c["name"], c["outcome"], c["seconds"], c["cpu_seconds"], c["cores"], c["threads_most"]), flush=True)
        if r["exit"] != 0: print("      stderr:", r["stderr_tail"][-600:].replace("\n", " | "), flush=True)
# The control: a theorem that does not exist must be turned away.
cg = group("control"); res = []; one_run(0, ["nanoda"], cg, P["theorem"] + "_no_such_theorem", res, time.time())
result["control"] = res[0]; print("\n== control (a theorem that does not exist): exit %s | %s" % (res[0]["exit"], res[0]["stderr_tail"][:300].replace("\n", " | ")), flush=True)
json.dump(result, open(OUT, "w", encoding="utf-8"), indent=1)
one = next(w for w in result["ways"] if w["way"] == "one"); two = next(w for w in result["ways"] if w["way"] == "two")
print("\none run takes %.1f s; two runs at once take %.1f s: a factor of %.2f" % (one["wall_seconds"], two["wall_seconds"], one["wall_seconds"] / two["wall_seconds"]))
good = all(w["all_accept"] for w in result["ways"]) and res[0]["exit"] == 1
print("ALL AS EXPECTED" if good else "NOT AS EXPECTED"); sys.exit(0 if good else 1)
