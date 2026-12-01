#!/usr/bin/env python3
"""exact.py DECODERS_JSON NAME MODE R OUT.cnf

Writes one question as a formula in DIMACS form: is there a circuit that adds R gates, each any function of two wires, to a
given set of wires and ends on a given function?

  MODE decoder      the given wires are five free bits, the function is the decoder's table of 32 rows (see decoders.py).
                    "No" for R means: no circuit of R gates computes that function of five bits.
  MODE completion   the given wires are the seven inputs and every gate of the answer's two counters, as the answer has them,
                    and the function is the whole one (at least 3 of 7, or exactly 3 of 7) on its 128 rows.
                    "No" for R means: no circuit that starts with these counters and adds R gates is right, whichever of the
                    counters' wires or of the inputs the added gates read. It is the wider question of the two.

What a formula says. Gate i (0 to R-1) picks one pair of wires among those before it, and has a table of four bits; its value
on row t is the table's bit at 2 * (value of the first wire) + (value of the second). The last gate's value is the function on
every row. Four things are added that lose no circuit of the SMALLEST size, so that "no" for every R' up to R means no
circuit of at most R gates (search.py therefore asks every R' from 1):

  1. no gate's table ignores one of its wires (such a gate is a constant, a copy or a complement, and can be taken out);
  2. every gate but the last is read by a later gate (an unread gate can be taken out);
  3. every gate but the last is 0 on row 0 (complement the gate and repair the tables of its readers: same number of gates);
  4. the gates before the last are in a fixed order: if gate i+1 does not read gate i, the pair of gate i is not after the
     pair of gate i+1. Every circuit has such an order: place the gates one at a time, always taking, among those whose two
     wires are already placed, the one with the earliest pair, and keeping the output gate for the end. If gate i+1 does not
     read gate i, both were ready when gate i was taken, so gate i had the earlier pair or the same.

Standard library only. The formula is deterministic: the same arguments give the same bytes."""
import itertools, json, sys


def problem(decoders_json, name, mode):
    """(wires, target, rows, note): each wire and the target as an integer whose bit t is the value on row t."""
    d = [x for x in json.load(open(decoders_json))["decoders"] if x["name"] == name][0]
    if mode == "decoder":
        rows = 32
        wires = [sum(1 << t for t in range(rows) if (t >> j) & 1) for j in range(5)]
        target = sum(1 << t for t in range(rows) if d["table"][t] == "1")
        return wires, target, rows, "five free bits; the function is the decoder table of %s" % name
    assert mode == "completion", mode
    rows = 128; gates = [tuple(g) for g in d["gates"]]; keep = d["encoder_gates"]
    cols = [[(x >> i) & 1 for x in range(rows)] for i in range(7)]
    for table, a, b in gates:
        cols.append([(table >> (2 * cols[a][x] + cols[b][x])) & 1 for x in range(rows)])
    mask = lambda col: sum(1 << t for t in range(rows) if col[t])
    return [mask(c) for c in cols[:7 + keep]], mask(cols[d["output_wire"]]), rows, "the seven inputs and the %d counter gates of %s; the function is the whole one" % (keep, name)


def encode(wires, target, rows, r, plain=False):
    """(number of variables, clauses, layout). layout lets decode() read a circuit out of a model.
    plain=True leaves the four additions out. That formula has a solution exactly when some circuit of at most r gates
    exists (a gate may then copy a wire, so a smaller circuit can be padded). It is slower, and selftest.py uses it to check
    the additions."""
    W = len(wires); n = 0; clauses = set()

    def new():
        nonlocal n
        n += 1; return n
    pairs = [[(j, k) for k in range(W + i) for j in range(k)] for i in range(r)]          # ordered by the second wire, then the first
    sel = [{p: new() for p in pairs[i]} for i in range(r)]
    fn = [[new() for _ in range(4)] for i in range(r)]
    x = [[None] * rows for i in range(r)]
    for i in range(r - 1):
        for t in range(0 if plain else 1, rows): x[i][t] = new()

    def val(j, t):
        """A wire's value on a row: ('c', 0 or 1) when it is fixed, ('v', variable) when the formula decides it."""
        if j < W: return ("c", (wires[j] >> t) & 1)
        i = j - W
        if i == r - 1: return ("c", (target >> t) & 1)
        if t == 0 and not plain: return ("c", 0)                                             # addition 3
        return ("v", x[i][t])
    for i in range(r):
        clauses.add(tuple(sorted(sel[i].values())))                                           # at least one pair
        for p, q in itertools.combinations(pairs[i], 2): clauses.add((-sel[i][p], -sel[i][q]))  # at most one
        f = fn[i]
        for bad in () if plain else ((0, 0, 0, 0), (1, 1, 1, 1), (0, 0, 1, 1), (1, 1, 0, 0), (0, 1, 0, 1), (1, 0, 1, 0)):   # addition 1; index 2a+b
            clauses.add(tuple(-f[c] if bad[c] else f[c] for c in range(4)))
        for (j, k) in pairs[i]:
            s = sel[i][(j, k)]
            for t in range(rows):
                vj, vk, vo = val(j, t), val(k, t), val(W + i, t)
                for a in (0, 1):
                    if vj[0] == "c" and vj[1] != a: continue
                    for b in (0, 1):
                        if vk[0] == "c" and vk[1] != b: continue
                        pre = [-s]
                        if vj[0] == "v": pre.append(-vj[1] if a else vj[1])
                        if vk[0] == "v": pre.append(-vk[1] if b else vk[1])
                        fb = f[2 * a + b]
                        if vo[0] == "c": clauses.add(tuple(pre + [fb if vo[1] else -fb]))
                        else:
                            clauses.add(tuple(pre + [-vo[1], fb])); clauses.add(tuple(pre + [vo[1], -fb]))
    for i in range(0 if plain else r - 1):                                                    # addition 2
        clauses.add(tuple(sorted(sel[i2][p] for i2 in range(i + 1, r) for p in pairs[i2] if W + i in p)))
    for i in range(0 if plain else r - 2):                                                    # addition 4, among the gates before the last
        order = {p: n_ for n_, p in enumerate(pairs[i + 1])}                                  # pairs[i] is a prefix of pairs[i + 1]
        for p in pairs[i]:
            for q in pairs[i + 1]:
                if W + i not in q and order[q] < order[p]: clauses.add((-sel[i][p], -sel[i + 1][q]))
    out = sorted(clauses, key=lambda c: (len(c), [abs(l) for l in c], c))
    return n, out, {"W": W, "r": r, "sel": sel, "fn": fn}


def dimacs(n, clauses, comment):
    return "".join("c %s\n" % line for line in comment) + "p cnf %d %d\n" % (n, len(clauses)) + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)


def decode(layout, true_vars):
    """The gates (table, a, b) of the circuit a model describes."""
    gates = []
    for i in range(layout["r"]):
        chosen = [p for p, v in layout["sel"][i].items() if v in true_vars]; assert len(chosen) == 1, chosen
        gates.append((sum(1 << c for c in range(4) if layout["fn"][i][c] in true_vars), chosen[0][0], chosen[0][1]))
    return gates


def right(wires, target, rows, gates):
    """Does the circuit (given wires, then these gates) end on the target? Evaluated row by row, apart from the formula."""
    cols = [[(w >> t) & 1 for t in range(rows)] for w in wires]
    for table, a, b in gates:
        assert a < len(cols) and b < len(cols)
        cols.append([(table >> (2 * cols[a][t] + cols[b][t])) & 1 for t in range(rows)])
    return all(cols[-1][t] == (target >> t) & 1 for t in range(rows))


if __name__ == "__main__":
    dj, name, mode, r, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    wires, target, rows, note = problem(dj, name, mode)
    n, clauses, _ = encode(wires, target, rows, r)
    open(out, "w").write(dimacs(n, clauses, ["exact.py %s %s %d" % (name, mode, r), note]))
    print(name, mode, "gates", r, "| variables", n, "| clauses", len(clauses))
