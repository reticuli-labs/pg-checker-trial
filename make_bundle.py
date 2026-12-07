#!/usr/bin/env python3
"""make_bundle.py ARCHIVE JUDGE_DIR GOAL_CHECKOUT PROBLEM OUT: turns a published Lean library into ONE answer in
several files for a problem of the goal target-sums, the way an answer in several files has to be sent, and lets the
problem's manifest in this checkout ask for it. A measurement's set-up: the maintainer's own code, which reads the
library's files and runs nothing of the author's.

- every module of the library becomes Proofs.<PROBLEM>.<its name>, and each import line that names a module of the
  library is renamed with it;
- every instance declared WITHOUT a name is given one, `namedHere_<module>_<line>`. Why: Lean 4.36.0 names such an
  instance after its class, and adds the first part of the module's name only when the class comes from a module
  with another first part. As published, every module's name has one part, so the names differ. Below an answer's
  module they all begin with `Proofs`, two sibling modules' instances get one name, and no module can import both
  (the first run of this workflow was rejected for that, `build_failed`). Nothing else in a file changes;
- the answer's file states the problem's theorem and closes it with the library's last theorem;
- the bundle is made by the checker's own function, read back by the checker's own reader with the form screen on,
  and written to OUT;
- the manifest of PROBLEM in GOAL_CHECKOUT gets a table `[answer]` (it must have none). Nothing else in the goal changes."""
import hashlib, json, pathlib, re, sys, tarfile

archive, judge_dir, goal, problem, out = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), sys.argv[4], pathlib.Path(sys.argv[5])
sys.path.insert(0, judge_dir)
import judge  # the checker's code at the commit the workflow fetched; importing it runs nothing

assert hashlib.sha256(archive.read_bytes()).hexdigest() == "689f8c61c770a8efb552f0a6fdf76124989a76f684373114e40b01e314597098", "not the published archive"
assert re.fullmatch(r"prime_range_4402_4738|prime_range_4739_6732", problem), problem
files = {}
with tarfile.open(archive, "r:xz") as t:
    for m in t:
        assert m.isfile() and "/" not in m.name and m.name not in files, m.name
        files[m.name] = t.extractfile(m).read()
manifest = json.loads(files["sha256.json"])
assert all(hashlib.sha256(files[k]).hexdigest() == v for k, v in manifest.items()), "a file is not the one its manifest names"
order = json.loads(files["order.json"])
assert len(order) == 796 == len(set(order)) and order[-1] == "FoldedTail" and all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", x) for x in order)
names = set(order); prefix = "Proofs.%s." % problem
IMPORT = re.compile(r"^import ([A-Za-z0-9_.]+)$")
INSTANCE = re.compile(r"^(\s*(?:@\[[^\]]*\]\s*)?(?:(?:private|local|scoped|protected)\s+)*instance\b)(\s*\(priority\s*:=[^)]*\))?(.*)$")
modules = {}; renamed = 0; kept = {}; given = 0; had = 0
for mod in order:
    lines = files[mod + ".lean"].decode("utf-8").split("\n")
    for i, line in enumerate(lines):
        if line.lstrip().startswith(("import", "public import", "private import", "meta import")):
            m = IMPORT.match(line)
            assert m, ("an import line of a shape this tool does not know", mod, line[:80])
            if m.group(1) in names: lines[i] = "import " + prefix + m.group(1); renamed += 1
            else: kept[m.group(1)] = kept.get(m.group(1), 0) + 1
            continue
        x = INSTANCE.match(line)
        if x:
            rest = x.group(3).lstrip()
            if re.match(r"[A-Za-z_]", rest): had += 1   # a name follows the keyword
            else:
                lines[i] = "%s%s namedHere_%s_%d %s" % (x.group(1), x.group(2) or "", mod, i + 1, rest); given += 1
    modules[prefix + mod] = "\n".join(lines)
answer = ("import TargetSums.Statements\nimport %sFoldedTail\n\ntheorem TargetSums.%s : TargetSums.%s.Statement := by\n"
          "  intro p lower _ _\n  exact TargetSums.folded_stock_tail p (by omega)\n") % (prefix, problem, problem)
raw = judge.one_form(answer, modules)
assert len(raw) <= judge.MAX_BUNDLE, ("the bundle is over the limit", len(raw))
a, m, bad = judge.read_modules(raw, "TargetSums." + problem, problem, 800)
assert bad is None and a == answer.encode("utf-8") and len(m) == 796, bad
out.write_bytes(raw)
man = goal / "proving-ground" / "problems" / (problem + ".toml")
text = man.read_text(encoding="utf-8")
assert "[answer]" not in text, "the manifest asks for an answer's form already"
man.write_text(text.rstrip("\n") + "\n\n[answer]\nmodules = 800\nbudget_seconds = 18000\n", encoding="utf-8")
assert (given, had) == (1126, 1), ("the instances are not the ones counted in the published library", given, had)
print("modules %d | import lines renamed %d | imports left as they were %s" % (len(modules), renamed, kept))
print("instances given a name %d | instances that had one %d" % (given, had))
print("Lean bytes as published %d | renamed %d | bundle %d bytes (limit %d) | largest module %d bytes (limit %d)" % (
    sum(len(files[x + ".lean"]) for x in order), sum(len(v.encode()) for v in modules.values()), len(raw), judge.MAX_BUNDLE,
    max(len(v.encode()) for v in modules.values()), judge.MAX_ANSWER))
print("bundle sha256", hashlib.sha256(raw).hexdigest())
print("the manifest of %s now asks: %s" % (problem, judge.asks(judge.manifest(str(goal), "problems", problem))))
