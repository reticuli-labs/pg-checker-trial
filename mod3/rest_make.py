#!/usr/bin/env python3
"""rest_make.py OUT_DIR

Writes, for each listing question that a hosted run left unfinished, the file of parts still to do, for a second run.
A part that was not finished and in which the first gate is a real gate reading the first two inputs is divided again
(336 smaller parts: the second gate's table and the third gate's pair of wires); those are the parts that were heavy.
Any other unfinished part is asked again as it is. Every part and every smaller part is still settled by the solver with
a replayed proof: nothing is left out on the strength of an argument.

Reads the parts already downloaded by collect.py under the run directories. Writes OUT_DIR/<name>.cubes and prints,
for each question, how many parts are done and how many are asked."""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import splice  # noqa: E402

DL = os.environ["LIST_DL"]      # the directory collect.py keeps the runs' parts in
# name, family, r, gates, (run, artifact prefix) of the first run
QUESTIONS = [("thr-5-2-10", "thr", 2, 10, "46712964009"), ("sym-5-2-10", "sym", 2, 10, "46717782856"), ("mod3-opt-5-0", "mod3", 0, 10, "46693968494"),
             ("thr-5-2-9", "thr", 2, 9, "46712964009"), ("thr-5-3-9", "thr", 3, 9, "46712964009"), ("thr-5-3-8", "thr", 3, 8, "46712964009")]
out = sys.argv[1]; os.makedirs(out, exist_ok=True); n = 5; want = splice.cube_list(n)
# The parts that can hold circuits at all: the first gate's table is 0 on the all-zero input and reads both its wires, and
# the second gate's pair respects "inputs are used in order" (the first gate reads inputs 0 and 1, and is wire 5). The
# others are refuted at once and are asked again whole. Which parts are divided is only a matter of speed.
real = lambda cube: cube.split(":")[0] in ("2", "4", "6", "8", "14") and cube.split(":", 1)[1] in ("0:1", "0:2", "1:2", "2:3", "0:5", "1:5", "2:5")
for name, family, r, s, run in QUESTIONS:
    have = set()
    for f in glob.glob(os.path.join(DL, "run_%s" % run, name + "-job*", "part_*.json")):
        q = json.load(open(f)); assert (q["n"], q["r"], q["gates"]) == (n, r, s), f
        if q["complete"] and q["certified"]: have.add(q["cube"])
    missing = [c for c in want if c not in have]; lines = []
    for c in missing: lines += splice.sub_cubes(n, c) if real(c) else [c]
    # spread the divided parts of one heavy part over the jobs: order by smaller part first, then by the part it came from
    lines.sort(key=lambda c: (len(c.split(":")) == 3, c.split(":")[3:], c.split(":")[:3]))
    open(os.path.join(out, name + ".cubes"), "w").write("\n".join(lines) + "\n")
    print("%-14s %s (5, %d) in %d gates: %d of %d parts done; %d not done, %d of them divided again; %d parts asked now" % (
        name, family, r, s, len(have), len(want), len(missing), sum(real(c) for c in missing), len(lines)))
