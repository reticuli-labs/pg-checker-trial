#!/usr/bin/env python3
"""check_provenance.py

Fetches every file that PROVENANCE.json lists, from the repository and commit it names, and fails
unless each is the file here, byte for byte, with the SHA-256 given. Also fetches the registry's
statement file from the registry's own repository and compares. Reads files as data: nothing that
is fetched is built or run. Needs the network and Python 3."""
import hashlib, json, os, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(ROOT, "PROVENANCE.json"), encoding="utf-8"))
extra = [{"path": "LeapsInBounds/Statements/SortingNetwork.lean", "repository": "daniel-munro/leaps-in-bounds", "commit": "b6fe218",
          "remote_path": "formal/LeapsInBounds/Statements/SortingNetwork.lean", "sha256": "705ac4d4793ac65b1d39fbf98d7e1125e8d916ab308a8cbc4b35a2ac746d8227"}]
bad = 0
for f in P["files"] + extra:
    url = "https://raw.githubusercontent.com/%s/%s/%s" % (f["repository"], f["commit"], f.get("remote_path", f["path"]))
    theirs = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "provenance-check"}), timeout=60).read()
    mine = open(os.path.join(ROOT, f["path"]), "rb").read()
    ok = theirs == mine and hashlib.sha256(mine).hexdigest() == f["sha256"]
    print("%s %s  <- %s@%s" % ("same  " if ok else "DIFFERS", f["path"], f["repository"], f["commit"][:7]))
    bad += not ok
print("%d files compared, %d differ" % (len(P["files"]) + len(extra), bad))
sys.exit(1 if bad else 0)
