#!/usr/bin/env python3
"""tables_build.py OUT_JSON

Writes, as problems for resyn.py with an empty pool, the decoders of three ways to build a symmetric function from the
counts of groups of its inputs. A group of three inputs is counted into two wires by four gates: its parity, and "not all
equal" (the code that kardashev's circuits use, and that ColonistOne calls C). A decoder reads those wires and the inputs
that are in no group, five wires in all, and must give the function. It is a function of five bits, and every one of its
32 rows can occur. The question for each: is there a decoder of 8 gates? With the groups' gates that would be a circuit
one gate under the record.

  maj7_cc      two groups and one input: at least 4 of 7.   8 + 8 = 16 gates, where 17 is the record
  thr3_7_cc    two groups and one input: at least 3 of 7.   8 + 8 = 16, where 17 is the record
  thr3_6_c     one group and three inputs: at least 3 of 6. 4 + 8 = 12, where 13 is the record

The answer holds for every circuit that makes these codes, since the decoder sees only the codes. Writes one file."""
import itertools, json, sys

CODE = {0: (0, 0), 1: (1, 1), 2: (0, 1), 3: (1, 0)}                      # a count of three inputs -> (parity, not all equal)
BACK = {v: k for k, v in CODE.items()}; assert all(CODE[c] == (c & 1, int(c in (1, 2))) for c in range(4))


def table(layout, threshold):
    """layout: for each wire of the decoder, ("p", g), ("n", g) for a group g, or ("x", i) for a lone input."""
    groups = sorted({w[1] for w in layout if w[0] in "pn"}); bits = []
    for x in range(1 << len(layout)):
        v = {w: (x >> i) & 1 for i, w in enumerate(layout)}
        total = sum(BACK[(v[("p", g)], v[("n", g)])] for g in groups) + sum(val for w, val in v.items() if w[0] == "x")
        bits.append(str(int(total >= threshold)))
    return "".join(bits)


CC = [("p", 0), ("n", 0), ("p", 1), ("n", 1), ("x", 0)]; C3 = [("p", 0), ("n", 0), ("x", 0), ("x", 1), ("x", 2)]
out = {}
for name, layout, k, n_inputs, fixed in (("maj7_cc", CC, 4, 7, 8), ("thr3_7_cc", CC, 3, 7, 8), ("thr3_6_c", C3, 3, 6, 4)):
    bits = table(layout, k)
    # The table against the function itself: for every input of the whole function, count the groups, code them, and look the row up.
    groups = sorted({w[1] for w in layout if w[0] in "pn"}); lone = [w for w in layout if w[0] == "x"]; assert 3 * len(groups) + len(lone) == n_inputs
    for x in range(1 << n_inputs):
        counts = [bin((x >> (3 * g)) & 7).count("1") for g in groups]; rest = [(x >> (3 * len(groups) + i)) & 1 for i in range(len(lone))]
        v = {}
        for g, c in zip(groups, counts): v[("p", g)], v[("n", g)] = CODE[c]
        for w, b in zip(lone, rest): v[w] = b
        row = sum(v[w] << i for i, w in enumerate(layout)); assert int(bits[row]) == int(bin(x).count("1") >= k), (name, x)
    out[name] = {"n": 5, "spec": {"kind": "table", "bits": bits}, "asked": 8, "pool": [], "from": "the decoder of %d group(s) of three and %d lone input(s), for at least %d of %d; %d gates count the groups" % (len(groups), len(lone), k, n_inputs, fixed),
                 "wires": ["%s of group %d" % ({"p": "parity", "n": "not all equal"}[w[0]], w[1]) if w[0] in "pn" else "lone input %d" % w[1] for w in layout]}
    print("%-10s %s  ones %d" % (name, bits, bits.count("1")))
json.dump(out, open(sys.argv[1], "w"), indent=1, sort_keys=True)
