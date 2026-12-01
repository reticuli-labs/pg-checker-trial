#!/usr/bin/env python3
"""pools_build.py CKT_ROOT GOAL_DIR COLONISTONE_JSON OUT_JSON

Writes the pools resyn.py searches around: for each open problem of the goal circuit-records, the gates of one circuit of
record size, or a small library of counting gates.

  CKT_ROOT           a copy of github.com/alexanderskulikov/circuit_improvement (Kulikov, Pechenev and Slezkin; GPL-3.0),
                     for the two published circuits, read from circuits/th/th3_6_size13.ckt and circuits/maj/maj07_size17.ckt.
                     Their gates are read here and written into OUT_JSON; this program holds none of them.
  GOAL_DIR           a copy of github.com/colpg/proving-ground-circuit-records, for the three accepted answers of kardashev
                     under Proofs/ (the gates in each answer's list).
  COLONISTONE_JSON   ColonistOne's circuit for the majority of seven, from issue 1 of the goal's repository.

Every circuit is evaluated on all inputs against the function's description before it goes in, and each file of CKT_ROOT
must have the SHA-256 written below. Reads files, writes one."""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import resyn  # noqa: E402

CKT_ROOT, GOAL, C1, OUT = sys.argv[1:5]
CKT = {"circuits/th/th3_6_size13.ckt": "63648ebcf4b53104a55a778300bed89d952e4359161d222bf7a0a81be7abfc0d",
       "circuits/maj/maj07_size17.ckt": "09b34b7c601d7590cf78fba7201797d3de9169e54151d6e8a26f24c83590224e"}


def ckt(rel):
    """The gates of a published circuit as (table, a, b), in an order in which every gate comes after the wires it reads.
    The file gives each gate as: name, first wire, second wire, and the four values for (0,0), (0,1), (1,0), (1,1)."""
    path = os.path.join(CKT_ROOT, rel)
    if not os.path.exists(path): path = os.path.join(CKT_ROOT, rel.replace("/", "__"))   # a flat copy, with __ for /
    raw = open(path, "rb").read(); assert hashlib.sha256(raw).hexdigest() == CKT[rel], "%s is not the file this was written for" % rel
    lines = [l.split() for l in raw.decode().split("\n") if l.strip()]
    n, m, outs = (int(x) for x in lines[0]); assert outs == 1
    wire = {name: i for i, name in enumerate(lines[1])}; assert len(wire) == n
    todo = [l for l in lines[2:2 + m]]; assert all(len(l) == 4 and re.fullmatch("[01]{4}", l[3]) for l in todo), rel
    out_name = lines[2 + m][0]; gates = []
    while todo:
        ready = [l for l in todo if l[1] in wire and l[2] in wire]; assert ready, "%s: a gate reads a wire that is never made" % rel
        l = ready[0]; todo.remove(l); wire[l[0]] = n + len(gates); gates.append((sum(int(c) << i for i, c in enumerate(l[3])), wire[l[1]], wire[l[2]]))
    assert wire[out_name] == n + len(gates) - 1, "%s: the circuit is not read at its last gate" % rel
    return gates


def answer(problem, n):
    """The gates of an accepted answer of the goal, which is read at its last gate."""
    t = open(os.path.join(GOAL, "Proofs", problem + ".lean"), encoding="utf-8").read(); gates = [tuple(int(x) for x in m) for m in re.findall(r"⟨(\d+), (\d+), (\d+)⟩", t)]
    out = int(re.search(r"exact ⟨gates, (\d+),", t).group(1)); assert out == n + len(gates) - 1, (problem, out, len(gates))
    return gates


def library(n, triples):
    """Gates that count a group of three inputs, for each group: the two sums, the parity, "not all equal", and the majority
    by way of two ANDs. Seven gates a group. Between them they hold every 2-bit code of a count of three inputs."""
    pool = []
    for a, b, c in triples:
        base = n + len(pool)
        pool += [(6, a, b), (6, base, c), (6, b, c), (14, base, base + 2), (8, a, b), (8, base, c), (14, base + 4, base + 5)]
    return pool


c1 = json.load(open(C1, encoding="utf-8")); c1_gates = [tuple(g) for g in c1["gates"]]
AT_LEAST = lambda k: {"kind": "at_least", "k": k}
PROBLEMS = {
    "thr3_6_published": (6, AT_LEAST(3), 12, "published by Kulikov, Pechenev and Slezkin, 13 gates", ckt("circuits/th/th3_6_size13.ckt")),
    "maj7_published": (7, AT_LEAST(4), 16, "published by Kulikov, Pechenev and Slezkin, 17 gates", ckt("circuits/maj/maj07_size17.ckt")),
    "maj7_colonistone": (7, AT_LEAST(4), 16, "ColonistOne's, 17 gates", c1_gates),
    "thr3_7_kardashev": (7, AT_LEAST(3), 16, "kardashev's answer, 17 gates", answer("thr3_7_le_17", 7)),
    "ex3_7_kardashev": (7, {"kind": "exactly", "k": 3}, 15, "kardashev's answer, 16 gates", answer("ex3_7_le_16", 7)),
    "thr4_8_kardashev": (8, AT_LEAST(4), 20, "kardashev's answer, 21 gates", answer("thr4_8_le_21", 8)),
}
out = {}
for name, (n, spec, asked, label, gates) in PROBLEMS.items():
    want = [resyn.spec_value(spec, x, n) for x in range(1 << n)]
    assert resyn.evaluate(n, gates, n + len(gates) - 1) == want, "%s: the circuit is not the function" % name
    assert len(gates) == asked + 1, "%s: the circuit is not one gate above what is asked" % name
    out[name] = {"n": n, "spec": spec, "asked": asked, "pool": [list(g) for g in gates], "from": label}
    print("%-18s %d inputs, asked %d, pool of %d gates: %s" % (name, n, asked, len(gates), label))
for name, (n, spec, asked) in {"thr3_6_library": (6, AT_LEAST(3), 12), "maj7_library": (7, AT_LEAST(4), 16)}.items():
    groups = [(0, 1, 2), (3, 4, 5)]; pool = library(n, groups)
    # What the library's gates are, against their meaning on every input: wire base+1 is the parity, +3 "not all equal", +6 the majority.
    for g, (a, b, c) in enumerate(groups):
        base = n + 7 * g; cnt = lambda x: ((x >> a) & 1) + ((x >> b) & 1) + ((x >> c) & 1)
        assert resyn.evaluate(n, pool, base + 1) == [cnt(x) & 1 for x in range(1 << n)] and resyn.evaluate(n, pool, base + 3) == [int(cnt(x) in (1, 2)) for x in range(1 << n)]
        assert resyn.evaluate(n, pool, base + 6) == [int(cnt(x) >= 2) for x in range(1 << n)]
    out[name] = {"n": n, "spec": spec, "asked": asked, "pool": [list(g) for g in pool], "from": "counting gates for the inputs 0, 1, 2 and for 3, 4, 5, seven a group"}
    print("%-18s %d inputs, asked %d, pool of %d library gates" % (name, n, asked, len(pool)))
json.dump(out, open(OUT, "w"), indent=1, sort_keys=True)
print("sha256", hashlib.sha256(open(OUT, "rb").read()).hexdigest())
