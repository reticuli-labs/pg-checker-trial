#!/usr/bin/env python3
"""prefix_runs.py CHECKER EXPORT BUDGET_SECONDS OUT_JSON FRACTION [FRACTION ...]

A measurement, not a verdict. How much memory and time does one checker need as an export grows?

An export is one JSON value to a line, and every line refers only to lines before it, so its first N lines are an
export too, of fewer declarations. For each FRACTION, in the order given, this writes the first FRACTION of the
export's lines to a file and starts CHECKER on it by kernel_direct.py (the judge's own command and sandbox, the
control group's memory limit), and notes the exit code, the seconds and the most memory the control group was
seen to hold while it ran. It stops
after the first run that the memory limit killed or the budget stopped: a longer part would only end the same way.
The environment gives AXIOMS as kernel_direct.py wants it. Exits 0 whatever the checker found."""
import json, math, os, subprocess, sys, tempfile

checker, export, budget, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
fractions = [float(x) for x in sys.argv[5:]]
assert fractions == sorted(fractions) and all(0 < f <= 1 for f in fractions)
here = os.path.dirname(os.path.abspath(__file__))
total = sum(1 for _ in open(export, "rb")); size = os.path.getsize(export)
print("the export: %d lines, %d bytes" % (total, size), flush=True)
work = tempfile.mkdtemp(prefix="pg-prefix-", dir=os.environ.get("RUNNER_TEMP")); rows = []
for f in fractions:
    n = min(total, math.ceil(f * total)); part = os.path.join(work, "part.ndjson")
    with open(export, "rb") as src, open(part, "wb") as dst:
        for i, line in enumerate(src):
            if i >= n: break
            dst.write(line)
    rep = os.path.join(work, "report.json")
    if os.path.exists(rep): os.unlink(rep)
    r = subprocess.run([sys.executable, os.path.join(here, "kernel_direct.py"), checker, part, str(budget), rep], capture_output=True, text=True)
    try: d = json.load(open(rep, encoding="utf-8"))
    except (OSError, ValueError): d = {"outcome": "no report", "stderr_tail": (r.stdout + r.stderr)[-600:]}
    row = {"fraction": f, "lines": n, "bytes": os.path.getsize(part), **{k: d.get(k) for k in ("outcome", "exit_code", "seconds", "memory_seen_bytes", "memory_peak_bytes", "oom_kill", "stopped_at_budget")},
           "stderr_tail": (d.get("stderr_tail") or "")[-400:]}
    rows.append(row)
    mib = lambda b: None if b is None else round(b / 2 ** 20)
    print("%-13s %5.0f%% of the lines | %11d bytes | %-21s exit %-5s | %8s s | memory seen %s MiB (the group's peak so far %s MiB) | killed for memory: %s"
          % (checker, 100 * f, row["bytes"], row["outcome"], row["exit_code"], row["seconds"], mib(row["memory_seen_bytes"]), mib(row["memory_peak_bytes"]), row["oom_kill"]), flush=True)
    if row["stderr_tail"]: print("      its error output ends: " + row["stderr_tail"].replace("\n", " | ")[-300:], flush=True)
    json.dump({"kind": "a measurement, not a verdict", "checker": checker, "export_lines": total, "export_bytes": size, "budget_seconds": budget, "rows": rows},
              open(out, "w", encoding="utf-8"), indent=1)
    if row["oom_kill"] or row["stopped_at_budget"] or row["outcome"] == "no report": break
