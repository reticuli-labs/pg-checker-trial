#!/usr/bin/env python3
"""splice.py opt N R S OUT_JSON [--limit K] [--cube T:J:K] [--engine pysat] [--certify]
splice.py cubes N
splice.py merge OUT_JSON PART_JSON...
splice.py extend OPT_JSON N R C OUT_JSON [--first I --count K]

An experiment on the circuits that count modulo 3 (the goal mod3 of Proving Ground): is the function "the number of true
inputs among N leaves remainder R" computed by a circuit of S gates, where S is two more than the smallest circuit of one
of its restrictions?

The idea. Fix one input x to the value C. The function becomes the same kind of function of N-1 inputs, with remainder
R - C. A circuit for N inputs then becomes a circuit for the restriction, and the gates that read x can be taken out. If
the circuit has exactly two gates more than the restriction needs, then:

  - x is read by exactly two gates, A and B (an input read by three would lose three gates; and some input is read by
    two, or the function could not tell the three counts of a pair of inputs apart; the inputs are interchangeable, so
    call that input x);
  - with x = C, A and B each become a wire they read, or its complement, and no gate becomes constant (a constant gate
    would take the gates that read it out as well, and leave fewer gates than the restriction needs);
  - what is left, with those complements folded into the gates that read A and B, is a SMALLEST circuit D for the
    restriction.

So every such circuit is some smallest circuit D of the restriction with two gates spliced in. `opt` lists the smallest
circuits D, all of them, by asking a SAT solver again and again; `extend` tries every way to splice two gates that read x
into each D and says which give the function. If `opt` is complete and `extend` finds nothing, no circuit of S gates
exists.

A splice: gate A reads x and one wire of D (or B), and stands in for that wire at some of the places that read it; with
x = C it is that wire or its complement, and with x = 1 - C it is one of the three other things a gate can be: 0, 1, or
the opposite. The same for B. The output of D counts as one more place that reads a wire.

`opt` runs `cadical`. Both write one JSON file. The circuits are given as (table, first wire, second wire), wires
0..n-1 the inputs, bit 2a+b of the table the value on (a, b), as in the goal's Mod3/Defs.lean."""
import itertools, json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "resyn-reference"))
import exact  # noqa: E402


_CLASSES = {}


FAMILY = os.environ.get("SPLICE_FAMILY", "mod3")   # which functions (n, r) names. "mod3": the number of true inputs leaves remainder r. "thr": at least r inputs are true.
                  # "sym": any function of the NUMBER of true inputs, r being its list of values as bits (bit j for j true inputs).
                  # Both do not change when inputs are renamed, which is all that the formula and the splices use. Fixing an
                  # input to c turns (n, r) into (n - 1, r - c) in both, counted modulo 3 in the first only.


def target_mask(n, r):
    if FAMILY == "thr": return sum(1 << x for x in range(1 << n) if bin(x).count("1") >= r)
    if FAMILY == "sym": return sum(1 << x for x in range(1 << n) if (r >> bin(x).count("1")) & 1)   # r: bit j says the value when j inputs are true
    assert FAMILY == "mod3", FAMILY
    return sum(1 << x for x in range(1 << n) if bin(x).count("1") % 3 == r)


def gate_mask(table, a, b, full):
    """The value of a gate on every row at once: a and b are the masks of its two wires."""
    na, nb = full & ~a, full & ~b; out = 0
    if table & 1: out |= na & nb
    if table & 2: out |= na & b
    if table & 4: out |= a & nb
    if table & 8: out |= a & b
    return out


def wires_of(n, gates):
    full = (1 << (1 << n)) - 1; w = [sum(1 << x for x in range(1 << n) if (x >> i) & 1) for i in range(n)]
    for t, a, b in gates: w.append(gate_mask(t, w[a], w[b], full))
    return w


def permute_mask(mask, n, perm):
    """The function with its inputs renamed: input i becomes input perm[i]."""
    out = 0
    for x in range(1 << n):
        if (mask >> x) & 1: out |= 1 << sum(((x >> i) & 1) << perm[i] for i in range(n))
    return out


def shape(n, gates, out=None, perm=None):
    """A circuit as the set of its gates' functions, each with the two functions it reads, whatever order the gates are in
    and whichever of a function and its complement each inner wire carries (a complement costs nothing: it folds into the
    gates that read the wire). Every wire but the output is taken as the one of the two that is 0 on the all-zero input."""
    w = wires_of(n, gates); out = n + len(gates) - 1 if out is None else out; full = (1 << (1 << n)) - 1
    if perm is not None: w = [permute_mask(m, n, perm) for m in w]
    norm = lambda i: w[i] if i == out or not (w[i] & 1) else w[i] ^ full
    return tuple(sorted((norm(n + i), min(norm(a), norm(b)), max(norm(a), norm(b))) for i, (t, a, b) in enumerate(gates)))


def canonical(n, gates, out=None):
    """One description for a circuit and all its renamings of the inputs, exact: two circuits get the same one exactly
    when one is the other with its inputs renamed (and its gates reordered, and inner wires complemented).
    Trying every renaming is slow for seven inputs, so the inputs are first sorted by something a renaming carries along
    with them (for each input, what the gates look like where that input is true), and only inputs that tie are tried in
    every order. A circuit and its renaming sort the same way, so the smallest description over those orders is the same."""
    if n not in _CLASSES:
        rows = 1 << n
        _CLASSES[n] = ([sum(1 << x for x in range(rows) if bin(x).count("1") == k) for k in range(n + 1)], [sum(1 << x for x in range(rows) if (x >> i) & 1) for i in range(n)])
    W, X = _CLASSES[n]; w = wires_of(n, gates); o = n + len(gates) - 1 if out is None else out; full = (1 << (1 << n)) - 1
    norm = [w[i] if i == o or not (w[i] & 1) else w[i] ^ full for i in range(n + len(gates))]
    sig = [tuple(sorted(tuple(bin(norm[n + g] & X[i] & k).count("1") for k in W) for g in range(len(gates)))) for i in range(n)]
    groups = {}
    for i in range(n): groups.setdefault(sig[i], []).append(i)
    ordered = [groups[k] for k in sorted(groups)]; best = None
    for choice in itertools.product(*[itertools.permutations(g) for g in ordered]):
        seq = [i for part in choice for i in part]; perm = [0] * n                 # input seq[j] becomes input j
        for j, i in enumerate(seq): perm[i] = j
        cand = shape(n, gates, out, perm)
        if best is None or cand < best: best = cand
    return best


def key(n, gates, out=None):
    """A description of a circuit that renaming the inputs does not change, cheap to make: for every gate, how many inputs
    of each weight make it true, the same count with each single input true (as a sorted list), and that for the two wires
    it reads. Two circuits of one shape have one key. Two shapes could share a key, so a count of keys is a count of AT
    LEAST that many shapes, never more."""
    if n not in _CLASSES:
        rows = 1 << n
        _CLASSES[n] = ([sum(1 << x for x in range(rows) if bin(x).count("1") == k) for k in range(n + 1)], [sum(1 << x for x in range(rows) if (x >> i) & 1) for i in range(n)])
    W, X = _CLASSES[n]; w = wires_of(n, gates); out = n + len(gates) - 1 if out is None else out; full = (1 << (1 << n)) - 1
    def inv(i):
        m = w[i] if i == out or not (w[i] & 1) else w[i] ^ full
        return (tuple(bin(m & k).count("1") for k in W), tuple(sorted(tuple(bin(m & x & k).count("1") for k in W) for x in X)))
    iv = [inv(i) for i in range(n + len(gates))]
    return repr(tuple(sorted((iv[n + i], min(iv[a], iv[b]), max(iv[a], iv[b])) for i, (t, a, b) in enumerate(gates))))


def restrict(n, gates, out, var, c):
    """The circuit with input `var` fixed to c, tidied: a gate that has become constant, or a copy or complement of a
    wire, is taken out and folded into the gates that read it, and gates the output does not rest on are dropped.
    Returns (gates on n-1 inputs, output wire), with the gate it is read at last. None if the output is no gate."""
    # each old wire becomes ("c", bit) or ("w", new wire, complemented?)
    val = []; new = []; m = n - 1
    for i in range(n): val.append(("c", c) if i == var else ("w", i if i < var else i - 1, 0))
    for t, a, b in gates:
        A, B = val[a], val[b]
        f = lambda x, y: (t >> (2 * x + y)) & 1
        if A[0] == "c" and B[0] == "c": val.append(("c", f(A[1], B[1]))); continue
        if A[0] == "c" or (B[0] == "w" and A[0] == "w" and A[1] == B[1]):
            if A[0] == "c": g0, g1 = f(A[1], 0 ^ B[2]), f(A[1], 1 ^ B[2]); src = B[1]            # a function of B's wire alone
            else: g0, g1 = f(0 ^ A[2], 0 ^ B[2]), f(1 ^ A[2], 1 ^ B[2]); src = A[1]
            val.append(("c", g0) if g0 == g1 else ("w", src, 0 if (g0, g1) == (0, 1) else 1)); continue
        if B[0] == "c":
            g0, g1 = f(0 ^ A[2], B[1]), f(1 ^ A[2], B[1])
            val.append(("c", g0) if g0 == g1 else ("w", A[1], 0 if (g0, g1) == (0, 1) else 1)); continue
        tt = sum(f(x ^ A[2], y ^ B[2]) << (2 * x + y) for x in (0, 1) for y in (0, 1))
        if tt in (0, 15): val.append(("c", tt & 1)); continue
        if tt in (3, 12): val.append(("w", A[1], 0 if tt == 12 else 1)); continue                     # ignores its second wire
        if tt in (5, 10): val.append(("w", B[1], 0 if tt == 10 else 1)); continue                     # ignores its first
        new.append([tt, A[1], B[1]]); val.append(("w", m + len(new) - 1, 0))
    o = val[out]
    if o[0] != "w" or o[1] < m: return None
    if o[2]:                                                                     # the output is a gate's complement: turn that gate's table over
        k = o[1] - m; new[k][0] ^= 15
        for g in new:
            if g[1] == o[1]: g[0] = ((g[0] & 3) << 2) | ((g[0] >> 2) & 3)
            if g[2] == o[1]: g[0] = ((g[0] & 5) << 1) | ((g[0] >> 1) & 5)
    need = set(); stack = [o[1]]
    while stack:
        wv = stack.pop()
        if wv >= m and wv not in need: need.add(wv); stack += [new[wv - m][1], new[wv - m][2]]
    order = sorted(need - {o[1]}) + [o[1]]; place = {i: i for i in range(m)}
    for idx, wv in enumerate(order): place[wv] = m + idx
    assert all(new[wv - m][1] in place and new[wv - m][2] in place for wv in order)
    return [(new[wv - m][0], place[new[wv - m][1]], place[new[wv - m][2]]) for wv in order], m + len(order) - 1


def dual(n, gates):
    """The circuit with every input negated, folded into the tables of the gates that read inputs."""
    res = []
    for t, a, b in gates:
        if a < n: t = ((t & 3) << 2) | ((t >> 2) & 3)
        if b < n: t = ((t & 5) << 1) | ((t >> 1) & 5)
        res.append((t, a, b))
    return res


def build(n, d_gates, e, c):
    """The circuit a splice describes, as a list of gates and the wire it is read at. Made apart from the masks that
    extensions() works with, so that evaluating it is a second opinion."""
    m = n - 1; L = len(d_gates); (sA, pA, kA, RA), (sB, pB, kB, RB) = e["A"], e["B"]; chain = e["chain"]
    RA = {(int(g) if g != "out" else g, int(k)) for g, k in RA}; RB = {(int(g) if g != "out" else g, int(k)) for g, k in RB}
    place = {i: i for i in range(m)}; x = m; gates = []; new = {}

    def table_of(q, kind):
        """a(x, u): u xor q where x = c; 0, 1 or the opposite where it is not. Bit 2x+u."""
        at_c = (q, 1 - q); other = {"zero": (0, 0), "one": (1, 1), "flip": (1 - q, q)}[kind]
        rows = {c: at_c, 1 - c: other}
        return sum(rows[xv][u] << (2 * xv + u) for xv in (0, 1) for u in (0, 1))

    def after(wire):
        if wire == sA and chain != 1: gates.append((table_of(pA, kA), x, place[wire])); new["A"] = n + len(gates) - 1
        if wire == sB and chain != 2: gates.append((table_of(pB, kB), x, place[wire])); new["B"] = n + len(gates) - 1
        if wire == sA and chain == 1: gates.append((table_of(pA ^ pB, kA), x, new["B"])); new["A"] = n + len(gates) - 1
        if wire == sB and chain == 2: gates.append((table_of(pB ^ pA, kB), x, new["A"])); new["B"] = n + len(gates) - 1
    for wire in range(m): after(wire)
    for g, (t, a, b) in enumerate(d_gates):
        ia, ib = place[a], place[b]
        if (g, 0) in RA: ia = new["A"]; t = t if not pA else ((t & 3) << 2) | ((t >> 2) & 3)
        elif (g, 0) in RB: ia = new["B"]; t = t if not pB else ((t & 3) << 2) | ((t >> 2) & 3)
        if (g, 1) in RA: ib = new["A"]; t = t if not pA else ((t & 5) << 1) | ((t >> 1) & 5)
        elif (g, 1) in RB: ib = new["B"]; t = t if not pB else ((t & 5) << 1) | ((t >> 1) & 5)
        if g == L - 1 and e["last_table_turned"]: t ^= 15
        gates.append((t, ia, ib)); place[m + g] = n + len(gates) - 1; after(m + g)
    out = new["A"] if ("out", 0) in RA else new["B"] if ("out", 0) in RB else place[m + L - 1]
    return gates, out


def formula(n, r, s):
    """The question "a circuit of s gates for (n, r)" as clauses, with the inputs asked to be used in order.
    Returns (number of variables, clauses, layout, target)."""
    rows = 1 << n; ins = [sum(1 << x for x in range(rows) if (x >> i) & 1) for i in range(n)]; target = target_mask(n, r)
    nv, clauses, layout = exact.encode(ins, target, rows, s); clauses = [tuple(c) for c in clauses]
    # The function does not change when its inputs are renamed, so a circuit may be asked to use its inputs in order:
    # a gate reads input i+1 only if it, or an earlier gate, reads input i. Every circuit has a renaming that does.
    for i in range(n - 1):
        for g in range(s):
            earlier = [v for g2 in range(g + 1) for p, v in layout["sel"][g2].items() if i in p]
            for p, v in layout["sel"][g].items():
                if i + 1 in p and i not in p: clauses.append(tuple([-v] + earlier))
    return nv, clauses, layout, target


def cube_list(n):
    """Parts that together are the whole question: the table of the first gate (all sixteen) and the pair of wires the
    second gate reads (every pair among the inputs and the first gate). Every circuit of two or more gates is in exactly one."""
    return ["%d:%d:%d" % (t, j, k) for t in range(16) for k in range(n + 1) for j in range(k)]


def sub_cubes(n, cube):
    """A part divided again: by the table of the second gate (all sixteen) and the pair of wires the third gate reads.
    Every circuit of three or more gates that is in the part is in exactly one of these."""
    return ["%s:%d:%d:%d" % (cube, t2, j3, k3) for t2 in range(16) for k3 in range(n + 2) for j3 in range(k3)]


def all_smallest(n, r, s, limit, work, cube=None, engine="cadical", certify=False):
    """Every circuit of s gates for the function, one of each shape up to renaming the inputs, in the whole question or in
    one part of it. Returns (circuits, complete, solutions, certificate). With certify, `complete` is said only after the
    formula with every circuit found ruled out was refuted by `cadical` with a proof that lrat_check.py replayed."""
    nv, clauses, layout, target = formula(n, r, s); units = []
    if cube is not None:
        f = [int(x) for x in cube.split(":")]; t, j, k = f[:3]; assert len(f) in (3, 6), cube
        units = [(layout["fn"][0][c] if (t >> c) & 1 else -layout["fn"][0][c],) for c in range(4)] + [(layout["sel"][1][(j, k)],)]
        if len(f) == 6:                                                             # a part of a part: also the second gate's table and the third gate's pair
            t2, j3, k3 = f[3:]
            units += [(layout["fn"][1][c] if (t2 >> c) & 1 else -layout["fn"][1][c],) for c in range(4)] + [(layout["sel"][2][(j3, k3)],)]
    proj = [v for i in range(s) for v in layout["sel"][i].values()] + [v for i in range(s) for v in layout["fn"][i]]
    seen = {}; blocks = []; solved = 0; ended = False
    tag = "opt_%d_%d_%d%s" % (n, r, s, "" if cube is None else "_" + cube.replace(":", "_")); cnf = os.path.join(work, tag + ".cnf")
    write = lambda: open(cnf, "w").write("p cnf %d %d\n" % (nv, len(clauses) + len(units) + len(blocks)) + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses + units + blocks))

    def take(true):
        gates = exact.decode(layout, true); assert wires_of(n, gates)[-1] == target, "the solver's circuit is wrong"
        blocks.append(tuple(-v if v in true else v for v in proj)); seen.setdefault(repr(canonical(n, gates)), [list(g) for g in gates])
    if engine == "pysat":
        from pysat.solvers import Solver                                       # only to find circuits fast; nothing rests on its word
        with Solver(name="cadical153", bootstrap_with=[list(c) for c in clauses + units]) as sat:
            while solved < limit:
                if not sat.solve(): ended = True; break
                solved += 1; take({v for v in sat.get_model() if v > 0}); sat.add_clause(list(blocks[-1]))
    else:
        while solved < limit:
            write(); p = subprocess.run(["cadical", "-q", cnf], capture_output=True, text=True)
            if p.returncode == 20: ended = True; break
            assert p.returncode == 10, p.returncode; solved += 1
            take({int(v) for line in p.stdout.split("\n") if line.startswith("v ") for v in line.split()[1:] if int(v) > 0})
    cert = None
    if ended and certify:
        import hashlib, lrat_check
        write(); proof = cnf[:-4] + ".lrat"; t0 = time.time()
        p = subprocess.run(["cadical", "--lrat=true", "--binary=false", cnf, proof], capture_output=True, text=True)
        assert p.returncode == 20, ("with every circuit found ruled out, cadical does not say there is no other", p.returncode)
        o, a, d = lrat_check.check(cnf, proof)                                 # raises unless the proof is accepted
        cert = {"formula_sha256": hashlib.sha256(open(cnf, "rb").read()).hexdigest(), "clauses": len(clauses) + len(units) + len(blocks), "proof_steps": a, "proof_bytes": os.path.getsize(proof), "seconds": round(time.time() - t0, 1)}
        os.remove(proof)
    return list(seen.values()), ended and (cert is not None or not certify), solved, cert


def extensions(n, d_gates, r, c):
    """Every circuit of len(d_gates) + 2 gates for (n, r) that is the circuit D for (n-1, r-c) with two gates spliced in
    that read the new input x. Yields a description of each. Counts what it tried in extensions.tried.

    A spliced gate that is read at the output cannot have its complement folded into a reader. So where the output reads a
    spliced gate that is the complement of its wire when x = c, D is taken with its last table turned over: that is a
    smallest circuit of the complemented restriction, and the two are the same thing up to that one table."""
    m = n - 1; L = len(d_gates); rows = 1 << n; full = (1 << rows) - 1
    X = sum(1 << x for x in range(rows) if (x >> m) & 1); xc = X if c == 1 else full & ~X; xo = full & ~xc     # rows where x = c, and the others
    base = [sum(1 << x for x in range(rows) if (x >> i) & 1) for i in range(m)]
    target = target_mask(n, r); out_wire = m + L - 1
    readers = {w: [] for w in range(m + L)}                                     # the places that read each wire of D
    for g, (t, a, b) in enumerate(d_gates): readers[a].append((g, 0)); readers[b].append((g, 1))
    readers[out_wire].append(("out", 0))
    subsets = lambda items: [sub for k in range(len(items) + 1) for sub in itertools.combinations(items, k)]

    def spliced(src, pol, kind):
        """A spliced gate: (src xor pol) where x = c; where x is the other value: 0, 1, or the opposite of that."""
        here = src ^ full if pol else src
        return (here & xc) | (0 if kind == "zero" else xo if kind == "one" else (here ^ full) & xo)

    for sA in range(m + L):
        for sB in range(sA, m + L):
            # chain 0: A and B each read their wire. 1: A reads B. 2: B reads A. The last two only when both stand for one wire.
            for chain in ((0, 1, 2) if sA == sB else (0,)):
                for RA in subsets(readers[sA]):
                    if not RA and chain != 2: continue                           # a spliced gate must be read by something
                    left = [p for p in readers[sB] if p not in RA] if sA == sB else readers[sB]
                    for RB in subsets(left):
                        if not RB and chain != 1: continue
                        for pA, kA, pB, kB in itertools.product((0, 1), ("zero", "one", "flip"), (0, 1), ("zero", "one", "flip")):
                            # pA, pB: is the spliced gate the complement of the wire it stands for, when x = c
                            comp = pA if ("out", 0) in RA else pB if ("out", 0) in RB else 0
                            extensions.tried += 1
                            w = list(base) + [0] * L; A = B = None
                            for wire in range(m + L):
                                if wire >= m:
                                    g = wire - m; t, a, b = d_gates[g]; va, vb = w[a], w[b]
                                    if (g, 0) in RA: va = A; t = t if not pA else ((t & 3) << 2) | ((t >> 2) & 3)
                                    elif (g, 0) in RB: va = B; t = t if not pB else ((t & 3) << 2) | ((t >> 2) & 3)
                                    if (g, 1) in RA: vb = A; t = t if not pA else ((t & 5) << 1) | ((t >> 1) & 5)
                                    elif (g, 1) in RB: vb = B; t = t if not pB else ((t & 5) << 1) | ((t >> 1) & 5)
                                    if g == L - 1 and comp: t ^= 15
                                    w[wire] = gate_mask(t, va, vb, full)
                                if wire == sA and chain != 1: A = spliced(w[wire], pA, kA)
                                if wire == sB and chain != 2: B = spliced(w[wire], pB, kB)
                                if wire == sA and chain == 1: A = spliced(B, pA ^ pB, kA)
                                if wire == sB and chain == 2: B = spliced(A, pB ^ pA, kB)
                            res = A if ("out", 0) in RA else B if ("out", 0) in RB else w[out_wire]
                            if res == target: yield {"A": [sA, pA, kA, [list(map(str, p)) for p in RA]], "B": [sB, pB, kB, [list(map(str, p)) for p in RB]], "chain": chain, "last_table_turned": comp}


extensions.tried = 0


def main(argv):
    opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    if argv[1] == "opt":
        n, r, s, out = int(argv[2]), int(argv[3]), int(argv[4]), argv[5]; t0 = time.time()
        cube = opt("--cube", None)
        with tempfile.TemporaryDirectory() as work:
            circuits, complete, solved, cert = all_smallest(n, r, s, int(opt("--limit", "100000000")), work, cube, opt("--engine", "cadical"), "--certify" in argv)
        json.dump({"n": n, "r": r, "gates": s, "cube": cube, "complete": complete, "certified": cert is not None, "certificate": cert, "solutions": solved, "shapes": len(circuits), "circuits": circuits,
                   "shape_keys": sorted(repr(canonical(n, [tuple(g) for g in c_])) for c_ in circuits), "seconds": round(time.time() - t0, 1)}, open(out, "w"))
        print("n %d r %d, %d gates%s: %d solutions, %d shapes up to renaming the inputs, %s%s, %.0f s" % (n, r, s, "" if cube is None else ", part " + cube, solved, len(circuits), "complete" if complete else "NOT complete",
              "" if cert is None else ", proof of %s steps replayed" % format(cert["proof_steps"], ","), time.time() - t0)); return
    if argv[1] == "cubes":
        print("\n".join(sub_cubes(int(argv[2]), opt("--under", None)) if "--under" in argv else cube_list(int(argv[2])))); return
    if argv[1] == "merge":
        # merge OUT_JSON PART_JSON...: the parts of one question put together; complete only if every part is there and complete
        out, parts = argv[2], [json.load(open(f)) for f in argv[3:]]; n, r, s = parts[0]["n"], parts[0]["r"], parts[0]["gates"]
        assert all((q["n"], q["r"], q["gates"]) == (n, r, s) for q in parts), "parts of different questions"
        have = [q["cube"] for q in parts]; want = cube_list(n); assert len(set(have)) == len(have), "a part twice"
        seen = {}
        for q in parts:
            for c_ in q["circuits"]: seen.setdefault(repr(canonical(n, [tuple(g) for g in c_])), c_)
        complete = set(have) == set(want) and all(q["complete"] for q in parts); certified = complete and all(q["certified"] for q in parts)
        json.dump({"n": n, "r": r, "gates": s, "cube": None, "complete": complete, "certified": certified, "parts": len(parts), "parts_wanted": len(want), "solutions": sum(q["solutions"] for q in parts),
                   "proof_steps": sum((q["certificate"] or {}).get("proof_steps", 0) for q in parts), "shapes": len(seen), "circuits": list(seen.values()), "shape_keys": sorted(seen)}, open(out, "w"))
        print("n %d r %d, %d gates: %d of %d parts, %d solutions, %d shapes, %s%s" % (n, r, s, len(parts), len(want), sum(q["solutions"] for q in parts), len(seen), "complete" if complete else "NOT complete", ", every part certified" if certified else "")); return
    assert argv[1] == "extend"
    O = json.load(open(argv[2])); n, r, c, out = int(argv[3]), int(argv[4]), int(argv[5]), argv[6]
    assert O["n"] == n - 1 and O["r"] == (r - c) % 3, "these are not the smallest circuits of the restriction"
    first, count = int(opt("--first", "0")), int(opt("--count", str(len(O["circuits"])))); found = []; t0 = time.time(); extensions.tried = 0
    for i, d in enumerate(O["circuits"][first:first + count], first):
        d = [tuple(g) for g in d]
        for e in extensions(n, d, r, c):
            gates, o = build(n, d, e, c); assert len(gates) == len(d) + 2 and wires_of(n, gates)[o] == target_mask(n, r), "a splice that the masks accepted is not the function when built"
            found.append(dict(e, d=i, circuit=[list(g) for g in gates], out=o, shape=repr(canonical(n, gates, o))))
    shapes = sorted({f["shape"] for f in found})
    json.dump({"n": n, "r": r, "c": c, "gates": O["gates"] + 2, "from": argv[2], "restriction_complete": O["complete"], "circuits_tried_from": [first, first + count], "splices_tried": extensions.tried,
               "found": len(found), "shapes": shapes, "circuits": list({f["shape"]: {"circuit": f["circuit"], "out": f["out"]} for f in found}.values()), "seconds": round(time.time() - t0, 1)}, open(out, "w"), indent=1)
    print("n %d r %d with x = %d: %d smallest circuits of the restriction, %s splices tried, %d give the function, %d shapes, %.0f s" % (n, r, c, min(count, len(O["circuits"]) - first), format(extensions.tried, ","), len(found), len(shapes), time.time() - t0))


if __name__ == "__main__":
    main(sys.argv)
