#!/usr/bin/env python3
"""split_check.py NAME COMMAND CHALLENGE_EXPORT SOLUTION_EXPORT BUDGET_SECONDS OUT_JSON

A measurement, not a verdict. One run of the judge that ships with Lean (`lake comparator`) WITHOUT `--paranoid` and
with ONE external checker named in its configuration (`external_kernels`), so that the checkers of a large answer can
be timed one by one, each on a machine of its own. NAME `-` names no external checker: Lean's own kernel alone.
CHALLENGE_EXPORT `-` judges the project in the directory RUN_IN by building it (the small control), with no exports.

It times each checker from the judge's own lines, as the checker's judge.py does, reads the control group's memory
peak where setup.sh made one, and kills the whole process group at the budget. The modules, the theorem and the
permitted axioms come from the environment: CHALLENGE_MODULE, SOLUTION_MODULE, THEOREM, AXIOMS (a JSON list).
COMMAND may hold several words, split at spaces."""
import json, os, re, signal, subprocess, sys, tempfile, time

name, command, challenge, solution, budget, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
cfg = {"challenge_module": os.environ["CHALLENGE_MODULE"], "solution_module": os.environ["SOLUTION_MODULE"],
       "theorem_names": [os.environ["THEOREM"]], "permitted_axioms": json.loads(os.environ["AXIOMS"])}
if name != "-": cfg["external_kernels"] = {name: command.split(" ")}
work = tempfile.mkdtemp(); cfg_path = os.path.join(work, "cfg.json"); json.dump(cfg, open(cfg_path, "w", encoding="utf-8"))
empty = os.path.join(work, "empty"); os.mkdir(empty)
cmd = ["lake", "comparator", "--config", cfg_path]
if challenge != "-": cmd += ["--challenge-from-export", os.path.abspath(challenge), "--solution-from-export", os.path.abspath(solution)]
group = os.environ.get("PG_CGROUP", "")
# As judge.py does it: the shell puts itself into the control group and then becomes the judge.
if group and challenge != "-": cmd = ["bash", "-c", 'echo $$ | sudo -n tee "$0/cgroup.procs" > /dev/null && exec "$@"', group] + cmd
so, se = os.path.join(work, "out.txt"), os.path.join(work, "err.txt")
LINES = (("run", r"Running (.+) kernel on solution"), ("accepts", r"(.+) kernel accepts the solution"),
         ("rejected", r"(.+) kernel rejected the solution"), ("error", r"Error while interacting with (.+) kernel"))
first = {}; order = []; t0 = time.time(); state = {so: [0, b""], se: [0, b""]}


def look(last=False):
    seen = round(time.time() - t0, 1)
    for path, st in state.items():
        try:
            with open(path, "rb") as f: f.seek(st[0]); new = f.read()
        except OSError: continue
        st[0] += len(new); lines = (st[1] + new).split(b"\n"); st[1] = b"" if last else lines.pop()
        for raw in lines:
            line = raw.decode("utf-8", "replace").rstrip("\r")
            for word, pattern in LINES:
                m = re.fullmatch(pattern, line)
                if m and (word, m.group(1)) not in first:
                    first[(word, m.group(1))] = seen; order.append([seen, word, m.group(1)]); print("at %8.1f s: %s" % (seen, line), flush=True)


print("the judge's configuration:", json.dumps(cfg), "| budget", budget, "s | control group", group or "none", flush=True)
rc = None
with open(so, "wb") as fo, open(se, "wb") as fe:
    p = subprocess.Popen(cmd, cwd=os.environ.get("RUN_IN") or empty, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe, start_new_session=True)
    while True:
        try: p.wait(timeout=1); rc = p.returncode; break
        except subprocess.TimeoutExpired:
            look()
            if time.time() - t0 < budget: continue
            try: os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError): pass
            p.wait(); rc = None; break
secs = round(time.time() - t0, 1); look(True)
kernels = []
for k in sorted({n for _, n in first}, key=lambda n: min(v for (w, x), v in first.items() if x == n)):
    start = first.get(("run", k)); ends = [first[x] for x in (("accepts", k), ("rejected", k), ("error", k)) if x in first]
    kernels.append({"name": k, "outcome": "accepted" if ("accepts", k) in first else "rejected" if ("rejected", k) in first else "error" if ("error", k) in first else None,
                    "started_at": start, "seconds": None if start is None or not ends else round(min(ends) - start, 1)})


def read(path, key=None):
    try: text = open(path).read()
    except OSError: return None
    if key is None: return text.strip()
    m = re.search(r"^%s (\d+)$" % key, text, re.M); return int(m.group(1)) if m else None


tail = lambda path: open(path, "rb").read()[-3000:].decode("utf-8", "replace")
peak = read(os.path.join(group, "memory.peak")) if group else None
report = {"kind": "a measurement, not a verdict", "external_checker": None if name == "-" else {"name": name, "command": command},
          "exit_code": rc, "stopped_at_budget": rc is None, "seconds": secs, "budget_seconds": budget, "kernels": kernels, "lines": order,
          "memory_peak_bytes": int(peak) if peak and peak.isdigit() else None, "memory_max": read(os.path.join(group, "memory.max")) if group else None,
          "oom_kill": read(os.path.join(group, "memory.events"), "oom_kill") if group else None,
          "stdout_bytes": os.path.getsize(so), "stderr_bytes": os.path.getsize(se), "stdout_tail": tail(so), "stderr_tail": tail(se)}
json.dump(report, open(out, "w", encoding="utf-8"), indent=1)
print(json.dumps({k: v for k, v in report.items() if not k.endswith("_tail") and k != "lines"}))
print("STDOUT TAIL:\n" + report["stdout_tail"][-1500:]); print("STDERR TAIL:\n" + report["stderr_tail"][-1500:])
# EXPECT=accept: the judge must have exited 0. EXPECT=reject: it must have exited 1. EXPECT=not-accept: anything but 0.
# Without EXPECT this is a measurement and exits 0 whatever the judge said.
want = os.environ.get("EXPECT", "")
assert want in ("", "accept", "reject", "not-accept"), want
sys.exit(0 if want == "" or (want == "accept" and rc == 0) or (want == "reject" and rc == 1) or (want == "not-accept" and rc != 0) else 1)
