#!/usr/bin/env python3
"""check_standalone.py

Judges each certificate against a statement file that imports nothing but Mathlib
(Standalone/Challenge<n>.lean), with Lean's own judge, `lake comparator --paranoid`, inside the
sandbox of tools/build.sh. Standalone/jobs.json holds the six configurations. Fails unless the
judge accepts every one: exit code 0 and its closing line, both."""
import json, os, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
jobs = json.load(open(os.path.join("Standalone", "jobs.json"), encoding="utf-8"))
if not jobs: sys.exit("no job: that is a failure of this check, not a pass")
bad = 0
for j in jobs:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(j, f); cfg = f.name
    t0 = time.time()
    r = subprocess.run(["bash", os.path.join("tools", "build.sh"), "--judge", cfg], capture_output=True, text=True)
    os.unlink(cfg)
    out = r.stdout + r.stderr
    ok = r.returncode == 0 and "Your solution is okay!" in out
    lines = [l for l in out.split("\n") if l.strip() and not l.startswith("Exporting")]
    print("%s %-52s %5.0f s  %s" % ("accepted" if ok else "REFUSED ", j["theorem_names"][0], time.time() - t0, "" if ok else (lines[-1] if lines else "")[:300]), flush=True)
    if not ok:
        bad += 1
        print("\n".join(lines[-25:]))
print("%d judged, %d refused" % (len(jobs), bad))
sys.exit(1 if bad else 0)
