#!/usr/bin/env python3
"""opt_batch.py N R S JOB JOBS OUT_DIR [--workers W] [--python PY] [--cubes-file FILE]

Lists the smallest circuits of one function part by part: of the parts that `splice.py cubes N` names, this takes every
one whose number leaves remainder JOB on division by JOBS, W at a time, each as a run of `splice.py opt ... --cube ...
--engine pysat --certify` of its own, and leaves one file a part in OUT_DIR. A part that fails is reported and fails the
batch. Runs splice.py, which runs `cadical`."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); argv = sys.argv
opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
n, r, s, job, jobs, out = int(argv[1]), int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]), argv[6]
py = opt("--python", sys.executable); os.makedirs(out, exist_ok=True)
# --cubes-file FILE: the parts to take are the lines of FILE (parts of parts, written as splice.py writes them), not all parts.
cubes = open(opt("--cubes-file", ""), encoding="utf-8").read().split() if "--cubes-file" in argv else \
    subprocess.run([py, os.path.join(HERE, "splice.py"), "cubes", str(n)], capture_output=True, text=True, check=True).stdout.split()
mine = [(i, c) for i, c in enumerate(cubes) if i % jobs == job]


def part(ic):
    i, c = ic; o = os.path.join(out, ("part_%03d.json" % i) if "--cubes-file" not in argv else "part_%s.json" % c.replace(":", "_"))
    p = subprocess.run([py, os.path.join(HERE, "splice.py"), "opt", str(n), str(r), str(s), o, "--cube", c, "--engine", "pysat", "--certify"], capture_output=True, text=True)
    line = (p.stdout.strip().split("\n") or [""])[-1]
    print("part %3d %-8s exit %d  %s%s" % (i, c, p.returncode, line[:150], "" if p.returncode == 0 else "\n" + p.stderr[-800:]), flush=True)
    return p.returncode == 0 and os.path.exists(o)


with ThreadPoolExecutor(max_workers=int(opt("--workers", "4"))) as ex: ok = list(ex.map(part, mine))
done = [json.load(open(os.path.join(out, ("part_%03d.json" % i) if "--cubes-file" not in argv else "part_%s.json" % c.replace(":", "_")))) for (i, c), good in zip(mine, ok) if good]
print("SUMMARY n %d r %d gates %d job %d of %d: %d parts, %d failed, %d solutions, %d with circuits, all complete: %s" % (
    n, r, s, job, jobs, len(mine), ok.count(False), sum(d["solutions"] for d in done), sum(1 for d in done if d["solutions"]), all(d["complete"] and d["certified"] for d in done) and all(ok)), flush=True)
sys.exit(0 if all(ok) else 1)
