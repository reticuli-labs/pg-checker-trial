#!/usr/bin/env python3
"""layout2.py ARCHIVE GOAL_CHECKOUT: lays a restored Lean archive out inside a checkout of the goal target-sums as a
Lake library of its own (directory UpperRange3100, one module a file, in the order the archive's own order.json
gives), for a timed build on a hosted machine. The maintainer's own code: it runs nothing of the author's, and it
writes only inside GOAL_CHECKOUT. It checks the archive's hash and every file against the archive's manifest."""
import hashlib, json, pathlib, re, sys, tarfile

archive, goal = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
assert hashlib.sha256(archive.read_bytes()).hexdigest() == "c1ec8932c45dd5259d8bb45f950abd56152660a43f8f0ba5d041346516af1954", "not the archive the page names"
assert (goal / "lean-toolchain").read_text().strip() == "leanprover/lean4:v4.36.0" and (goal / "TargetSums/Statements.lean").is_file()
files = {}
with tarfile.open(archive, "r:xz") as t:
    for m in t:
        assert m.isfile() and "/" not in m.name and m.name not in files, m.name
        files[m.name] = t.extractfile(m).read()
manifest = json.loads(files["sha256.json"])
assert all(hashlib.sha256(files[k]).hexdigest() == v for k, v in manifest.items()), "a file is not the one its manifest names"
order = json.loads(files["order.json"])
assert isinstance(order, list) and len(order) == len(set(order)) and all(isinstance(x, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", x) for x in order)
assert all(x + ".lean" in manifest for x in order), "a module is not in the manifest"
lean = sorted(k[:-5] for k in files if k.endswith(".lean"))
assert lean == sorted(order), "the order file does not name exactly the archive's Lean files: %d and %d" % (len(lean), len(order))
d = goal / "UpperRange3100"; d.mkdir()
for mod in order: (d / (mod + ".lean")).write_bytes(files[mod + ".lean"])
lake = goal / "lakefile.toml"
lake.write_text(lake.read_text() + '\n[[lean_lib]]\nname = "UpperRange3100"\nsrcDir = "UpperRange3100"\nroots = []\nglobs = [\n' + "".join("  " + json.dumps(m) + ",\n" for m in order) + "]\n")
(goal / "order.json").write_text(json.dumps(order))
print("laid out %d modules, %d bytes of Lean; the last in the author's order is %s" % (len(order), sum(len(files[m + ".lean"]) for m in order), order[-1]))
