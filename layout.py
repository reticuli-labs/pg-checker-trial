#!/usr/bin/env python3
"""layout.py ARCHIVE GOAL_CHECKOUT: lays a published Lean library out inside a checkout of the goal target-sums, for a
timed build on a hosted machine. The layout is the one the library's author describes (a Lake library of its own in the
directory UpperRange4402, and one module TargetSums.Research.Upper4402 that states the theorem); this file is the
maintainer's own code and runs nothing of the author's. It also writes the two answers as offered (230 bytes each,
compared by SHA-256), each followed by a line that prints the axioms. Writes only inside GOAL_CHECKOUT."""
import hashlib, json, pathlib, re, sys, tarfile
archive, goal = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
assert hashlib.sha256(archive.read_bytes()).hexdigest() == "689f8c61c770a8efb552f0a6fdf76124989a76f684373114e40b01e314597098", "not the published archive"
assert (goal / "lean-toolchain").read_text().strip() == "leanprover/lean4:v4.36.0" and (goal / "TargetSums/Statements.lean").is_file()
files = {}
with tarfile.open(archive, "r:xz") as t:
    for m in t:
        assert m.isfile() and "/" not in m.name and m.name not in files, m.name
        files[m.name] = t.extractfile(m).read()
manifest = json.loads(files["sha256.json"])
assert all(hashlib.sha256(files[k]).hexdigest() == v for k, v in manifest.items()), "a file is not the one its manifest names"
order = json.loads(files["order.json"])
assert len(order) == 796 == len(set(order)) and order[-1] == "FoldedTail" and all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", x) for x in order)
assert all(x + ".lean" in manifest for x in order), "a module is not in the manifest"
d = goal / "UpperRange4402"; d.mkdir()
for mod in order: (d / (mod + ".lean")).write_bytes(files[mod + ".lean"])
facade = ("import FoldedTail\nnamespace TargetSums.Research\ntheorem upper4402 (n : Nat) (h : 4402 ≤ n) : ¬TargetSums.Avoidable n 3 :=\n"
          "  TargetSums.folded_stock_tail n h\nend TargetSums.Research\n")
(goal / "TargetSums/Research/Upper4402.lean").write_text(facade, encoding="utf-8")
lake = goal / "lakefile.toml"
lake.write_text(lake.read_text() + '\n[[lean_lib]]\nname = "UpperRange4402"\nsrcDir = "UpperRange4402"\nroots = []\nglobs = [\n' + "".join("  " + json.dumps(m) + ",\n" for m in order) + "]\n")
ANSWER = ("import TargetSums.Statements\nimport TargetSums.Research.Upper4402\n\ntheorem TargetSums.%s : TargetSums.%s.Statement := by\n"
          "  intro p lower _ _\n  exact TargetSums.Research.upper4402 p (by omega)\n")
for name, sha in (("prime_range_4402_4738", "a86db81a57b075bc47a3bbd3c374663d130bf8a7f981d2bc44d24024fdb51338"),
                  ("prime_range_4739_6732", "8c2067204fc8f39600abcc89a07b73b820dbf7321023b085251f80f9a69a5119")):
    raw = (ANSWER % (name, name)).encode("utf-8")
    assert len(raw) == 230 and hashlib.sha256(raw).hexdigest() == sha, "not the answer as offered: " + name
    (goal / ("answer_%s.lean" % name)).write_bytes(raw + ("#print axioms TargetSums.%s\n" % name).encode())
print("laid out %d modules, %d bytes of Lean, and two answers" % (len(order), sum(len(files[m + ".lean"]) for m in order)))
