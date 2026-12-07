#!/usr/bin/env python3
"""control_exports.py CHECKER_DIRECTORY OUT_DIRECTORY

Makes two small exports for the control of kernel_direct.py, from the checker's own control project:

  good.ndjson    the export of `Good`, which proves `Control.two_plus_two : (2 : Nat) + 2 = 4` by `decide`;
  false.ndjson   the same export with ONE expression changed: the number 4 is made 5. Its theorem then says that
                 2 + 2 = 5 and keeps the proof of 2 + 2 = 4, so a checker that replays the proof must refuse it.

The build and the export run in the checker's sandbox, by the checker's own functions (judge.py, which runs
nothing when it is imported). The environment gives AXIOMS, a JSON list. Exits 1, saying what it saw, unless
exactly one expression was changed."""
import json, os, shutil, sys

checker, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path.insert(0, os.path.join(checker, "judge"))
import judge  # noqa: E402

goal = os.path.join(out, "controls"); shutil.copytree(os.path.join(checker, "controls"), goal)
p = {"theorem": "Control.two_plus_two", "axioms": json.loads(os.environ["AXIOMS"])}
rc, o, e, _ = judge.in_sandbox(["lake", "build", "Good"], goal, 300)
if rc != 0: sys.exit("the control's good answer did not build: %s\n%s\n%s" % (rc, o[-2000:], e[-2000:]))
good, false = os.path.join(out, "good.ndjson"), os.path.join(out, "false.ndjson")
rc, _, e, _ = judge.export(goal, "Good", p, good, timeout=300)
if rc != 0: sys.exit("the control's good answer was not exported: %s\n%s" % (rc, e[-2000:]))


def four_to_five(x):
    """Changes every value 4 under a key `natVal`, at any depth, to 5. Returns how many it changed."""
    n = 0
    if isinstance(x, dict):
        for k, v in list(x.items()):
            if k == "natVal" and str(v) == "4" and type(v) in (str, int): x[k] = "5" if isinstance(v, str) else 5; n += 1
            else: n += four_to_five(v)
    elif isinstance(x, list):
        for v in x: n += four_to_five(v)
    return n


changed, literals, lines = 0, [], 0
with open(good, encoding="utf-8", newline="\n") as f, open(false, "w", encoding="utf-8", newline="\n") as g:
    for line in f:
        lines += 1; o = json.loads(line)
        if isinstance(o, dict) and "ie" in o:
            if "natVal" in line or "lit" in line.lower(): literals.append(line.strip()[:160])
            n = four_to_five(o)
            if n: changed += n; line = json.dumps(o, separators=(",", ":"), ensure_ascii=False) + "\n"
        g.write(line)
print("the good export: %d lines, %d bytes; expressions that hold a literal: %d" % (lines, os.path.getsize(good), len(literals)))
for l in literals[:40]: print("   ", l)
print("expressions changed from 4 to 5:", changed)
if changed != 1: sys.exit("expected to change exactly one expression")
