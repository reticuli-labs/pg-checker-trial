#!/usr/bin/env python3
"""batch.py POOLS_JSON NAME SIZE R FIRST COUNT PARTS WORK_DIR OUT_JSON [--seconds S] [--memory-mib M] [--workers N]

Asks COUNT parts of one question of resyn.py, the parts FIRST to FIRST+COUNT-1 of PARTS, N at a time, each as a run of
resyn.py of its own, and gathers what they say into OUT_JSON. A part that is found ends nothing: the others still run.
Runs resyn.py, which runs `cadical`."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); argv = sys.argv
opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
args = [a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and argv[i - 1] not in ("--seconds", "--memory-mib", "--workers")]
pools, name, size, r, first, count, parts, work, out = args[0], args[1], int(args[2]), int(args[3]), int(args[4]), int(args[5]), int(args[6]), args[7], args[8]
os.makedirs(work, exist_ok=True)


def part(i):
    o = os.path.join(work, "part_%d.json" % i)
    cmd = [sys.executable, os.path.join(HERE, "resyn.py"), pools, name, str(size), str(r), os.path.join(work, "p%d" % i), o, "--seconds", opt("--seconds", "3600"), "--memory-mib", opt("--memory-mib", "3200")]
    if parts > 1: cmd += ["--cube", "%d/%d" % (i, parts)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    print("part %d of %d: exit %d\n%s%s" % (i, parts, p.returncode, p.stdout, p.stderr[-1500:]), flush=True)
    return json.load(open(o)) if p.returncode == 0 and os.path.exists(o) else {"run": {"cube": [i, parts], "verdict": "failed", "exit": p.returncode, "error": p.stderr[-600:]}}


with ThreadPoolExecutor(max_workers=int(opt("--workers", "4"))) as ex: got = list(ex.map(part, range(first, first + count)))
runs = [g["run"] for g in got]; verdicts = sorted({x["verdict"] for x in runs})
json.dump({"name": name, "size": size, "new_gates": r, "parts": parts, "first": first, "count": count, "solver": got[0].get("solver"), "pools_sha256": got[0].get("pools_sha256"), "runs": runs}, open(out, "w"), indent=1)
print("SUMMARY %s size %d new gates %d parts %d..%d of %d: %s" % (name, size, r, first, first + count - 1, parts, ", ".join("%s %d" % (v, sum(x["verdict"] == v for x in runs)) for v in verdicts)), flush=True)
for x in runs:
    if x["verdict"] == "found": print("FOUND", json.dumps(x["circuit"]), "read at wire", x["output_wire"], "gates", x["gates_total"], flush=True)
sys.exit(1 if "failed" in verdicts else 0)
