#!/usr/bin/env python3
"""inventory.py ARCHIVE OUT_DIR: says what a restored Lean archive holds, without building or running any of it:
how many files, how many bytes, the largest, and how large it would be as one JSON bundle of module texts. Writes a
listing (bytes, lines, name) and the archive's own README into OUT_DIR. The maintainer's own code."""
import collections, hashlib, json, pathlib, re, sys, tarfile

archive, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
WANT = "c1ec8932c45dd5259d8bb45f950abd56152660a43f8f0ba5d041346516af1954"   # the page's and the kit's own figure
got = hashlib.sha256(archive.read_bytes()).hexdigest()
print("archive: %d bytes | SHA-256 %s | %s" % (archive.stat().st_size, got, "as the page says" if got == WANT else "NOT the page's " + WANT))
out.mkdir(exist_ok=True)
rows, texts, other = [], {}, []
with tarfile.open(archive, "r:xz") as t:
    for m in t:
        if not m.isfile():
            other.append((m.name, "not a plain file")); continue
        data = t.extractfile(m).read()
        if m.name.endswith(".lean"):
            rows.append((len(data), data.count(b"\n"), m.name)); texts[m.name] = data.decode("utf-8")
        else:
            other.append((m.name, len(data)))
            if m.name.lower().startswith("readme") or m.name.endswith((".md", ".txt")):
                (out / ("archive_" + m.name.replace("/", "_"))).write_bytes(data)
                print("=" * 12, m.name); print(data.decode("utf-8", "replace")[:6000])
rows.sort()
total = sum(r[0] for r in rows)
KIB = 1024
print("Lean files: %d | bytes: %d (%.2f MiB) | lines: %d" % (len(rows), total, total / 2**20, sum(r[1] for r in rows)))
print("other files: %d | %s" % (len(other), other[:40]))
print("largest fifteen:"); [print("   %9d bytes  %7d lines  %s" % r) for r in rows[-15:]]
for cap in (64, 128, 256, 512, 1024):
    over = [r for r in rows if r[0] > cap * KIB]
    print("over %4d KiB: %4d files, %d bytes together" % (cap, len(over), sum(r[0] for r in over)))
print("median file: %d bytes | files under 4 KiB: %d" % (rows[len(rows) // 2][0], sum(1 for r in rows if r[0] < 4 * KIB)))
depth = collections.Counter(r[2].count("/") for r in rows); print("directories deep (count of files):", dict(depth))
stems = [r[2][:-5].split("/")[-1] for r in rows]
print("names that fit [A-Za-z_][A-Za-z0-9_]{0,62}: %d of %d | names that differ only in case: %d | longest name: %d characters"
      % (sum(1 for s in stems if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,62}", s)), len(stems), len(stems) - len({s.lower() for s in stems}), max(map(len, stems))))
bundle = json.dumps({"answer": "x" * 230, "modules": {"Proofs.stand_in_stem_of_21_c." + s: texts[r[2]] for s, r in zip(stems, rows)}},
                    sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
print("as one JSON bundle (sorted keys, no spaces, not ASCII-escaped, a stand-in stem of 21 characters): %d bytes (%.2f MiB)" % (len(bundle), len(bundle) / 2**20))
imports = collections.Counter()
for r in rows:
    for line in texts[r[2]].split("\n"):
        if line.startswith("import "): imports[line.split()[1].split(".")[0]] += 1
        elif line.strip() and not line.startswith(("--", "/-")): break
print("first segments of what the files import:", dict(imports.most_common(12)))
words = collections.Counter()
for r in rows:
    for w in ("native_decide", "sorry", "axiom ", "unsafe ", "implemented_by", "decide +kernel", "bv_decide", "set_option maxRecDepth", "set_option maxHeartbeats"):
        if w in texts[r[2]]: words[w] += 1
print("files that hold each of these words:", dict(words))
(out / "listing.tsv").write_text("".join("%d\t%d\t%s\n" % r for r in rows), encoding="utf-8")
print("listing written: %d rows" % len(rows))
