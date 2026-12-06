#!/usr/bin/env python3
"""fetch_kit.py OUT_DIR: fetches one page of the library's author, takes the replay kit that the page embeds as a
download, compares its SHA-256 with the one the maintainer computed from a copy of the page saved on 2026-12-06, and
unpacks its five files into OUT_DIR. This file is the maintainer's own code and runs nothing of the author's."""
import base64, hashlib, io, pathlib, re, sys, tarfile, urllib.request

PAGE = "https://subset-sum-proofs.the-colony.cc/composites.html"
NAME = "all-from-3100-replay-kit.tar.xz"
SHA = "040bee50dfd32e308b754de03cb79a7cc0b047b87805f9f6f533512d50985d5f"
FILES = {"README.txt", "proof.patch.zst", "reconstruction.json", "restore.py", "sha256.json"}

out = pathlib.Path(sys.argv[1])
req = urllib.request.Request(PAGE, headers={"User-Agent": "Mozilla/5.0 (compatible; fetch)"})
html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
found = re.findall(r'<a\s+download="%s"\s+href="data:application/x-xz;base64,([^"]+)"' % re.escape(NAME), html)
assert len(found) == 1, "the page does not hold exactly one download of that name: %d" % len(found)
raw = base64.b64decode(found[0], validate=True)
got = hashlib.sha256(raw).hexdigest()
assert got == SHA, "the kit on the page is not the one read on 2026-12-06: " + got
out.mkdir()
with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as t:
    members = [m for m in t]
    assert all(m.isfile() for m in members) and {m.name for m in members} == FILES and len(members) == len(FILES), [m.name for m in members]
    for m in members:
        (out / m.name).write_bytes(t.extractfile(m).read())
print("kit: %d bytes, SHA-256 as read; unpacked %s" % (len(raw), ", ".join(sorted(FILES))))
