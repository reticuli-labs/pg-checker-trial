#!/usr/bin/env python3
"""thr.py size N K MAXGATES            the smallest number of gates for "at least K of N inputs are true", by asking 1, 2, ...
thr.py list N K S OUT [--limit L]     circuits of S gates for it, one of each shape; complete if the solver ran dry
thr.py tight N K                      the check of the method on a case small enough to list whole (see below)
thr.py probe LIST_JSON N K OUT [--at C] [--first I --count M]   every way to splice two gates into each circuit of LIST_JSON that gives "at
                                      least K of N". The list is for N-1 inputs and at least K - C: what fixing the new
                                      input to C (0 unless said) leaves

The same idea as for counting modulo 3, on threshold functions. Fix an input x of a circuit for "at least K of N" to 0.
What is left computes "at least K of N-1". If that needs two gates fewer than the circuit has, then: at most two gates
read x; some input is read by two gates (the first gate reads two inputs, and if nothing else read either of them the
rest of the circuit would see them through one bit, while fixing the two gives three different functions); and for an
input read by two gates, at x = 0 both become a copy of a wire or its complement and nothing else goes. So the circuit
is a SMALLEST circuit for "at least K of N-1" with two gates spliced in that read the new input.

So where "at least K of N-1" needs s gates, a circuit of s + 2 gates for "at least K of N" exists exactly when some
smallest circuit one input lower has such a splice. `probe` tries them all for the circuits it is given. A yes is a
circuit, evaluated on every input here. A no is a proof only if the list is complete and s is really the smallest.

`tight` checks this on a case where everything can be listed: it finds N, K with size(N, K) = size(N-1, K) + 2 among
small ones, lists all smallest circuits of both by solver, and asks that the splices of the lower list give exactly the
upper list.

Needs python-sat. Uses splice.py with its family switched to thresholds."""
import json, os, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import splice  # noqa: E402

splice.FAMILY = "thr"


def exists(n, k, s):
    from pysat.solvers import Solver
    nv, clauses, layout, target = splice.formula(n, k, s)
    with Solver(name="cadical153", bootstrap_with=[list(c) for c in clauses]) as sat: return sat.solve()


def size(n, k, top):
    for s in range(1, top + 1):
        if exists(n, k, s): return s
    return None


def listing(n, k, s, limit=10 ** 9):
    with tempfile.TemporaryDirectory() as work:
        circuits, complete, solved, cert = splice.all_smallest(n, k, s, limit, work, None, "pysat", False)
    return [[tuple(g) for g in c] for c in circuits], complete, solved


def splices(n, k, lower, c=0):
    """Shapes of circuits for (n, k) that are a circuit of `lower` (for n-1 inputs, at least k - c: what fixing the new
    input to c leaves) with two gates spliced in."""
    found = {}; splice.extensions.tried = 0
    for d in lower:
        for e in splice.extensions(n, d, k, c):
            gates, o = splice.build(n, d, e, c); assert len(gates) == len(d) + 2 and splice.wires_of(n, gates)[o] == splice.target_mask(n, k)
            found.setdefault(repr(splice.canonical(n, gates, o)), ([list(g) for g in gates], o))
    return found, splice.extensions.tried


if __name__ == "__main__":
    argv = sys.argv; opt = lambda key, d: argv[argv.index(key) + 1] if key in argv else d; t0 = time.time()
    if argv[1] == "size":
        n, k, top = int(argv[2]), int(argv[3]), int(argv[4]); print("at least %d of %d: %s gates (asked up to %d), %.0f s" % (k, n, size(n, k, top), top, time.time() - t0))
    elif argv[1] == "list":
        n, k, s, out = int(argv[2]), int(argv[3]), int(argv[4]), argv[5]; C, complete, solved = listing(n, k, s, int(opt("--limit", str(10 ** 9))))
        json.dump({"family": "thr", "n": n, "r": k, "gates": s, "complete": complete, "solutions": solved, "shapes": len(C), "circuits": [[list(g) for g in c] for c in C],
                   "shape_keys": sorted(repr(splice.canonical(n, c)) for c in C)}, open(out, "w"))
        print("at least %d of %d in %d gates: %d solutions, %d shapes, %s, %.0f s" % (k, n, s, solved, len(C), "complete (the solver ran dry; no proof kept)" if complete else "NOT complete", time.time() - t0))
    elif argv[1] == "tight":
        n, k = int(argv[2]), int(argv[3]); lo, hi = size(n - 1, k, 12), size(n, k, 12)
        print("at least %d of %d needs %d gates, at least %d of %d needs %d" % (k, n - 1, lo, k, n, hi))
        if hi != lo + 2: print("not a case where two gates are the difference: nothing to check here"); sys.exit(2)
        L, c1, _ = listing(n - 1, k, lo); U, c2, _ = listing(n, k, hi); assert c1 and c2
        want = {repr(splice.canonical(n, c)) for c in U}; got, tried = splices(n, k, L)
        ok = set(got) == want
        print("%s  smallest circuits: %d shapes below, %d above; splices of the lower list give %d shapes, the same ones: %s (%s splices tried), %.0f s" % (
            "ok  " if ok else "FAIL", len(L), len(U), len(got), ok, format(tried, ","), time.time() - t0)); sys.exit(0 if ok else 1)
    else:
        assert argv[1] == "probe"
        O = json.load(open(argv[2])); n, k, out = int(argv[3]), int(argv[4]), argv[5]; at = int(opt("--at", "0"))
        assert O.get("family") == "thr" and O["n"] == n - 1 and O["r"] == k - at, "the list is not for what fixing the new input to %d leaves" % at
        first, count = int(opt("--first", "0")), int(opt("--count", str(len(O["circuits"]))))
        got, tried = splices(n, k, [[tuple(g) for g in c] for c in O["circuits"][first:first + count]], at)
        json.dump({"family": "thr", "n": n, "k": k, "new_input_fixed_to": at, "gates": O["gates"] + 2, "from": os.path.basename(argv[2]), "list_complete": O["complete"], "list_certified": bool(O.get("certified")), "lower_shapes": len(O["circuits"]), "tried_from": [first, min(first + count, len(O["circuits"]))], "splices_tried": tried,
                   "found_shapes": len(got), "circuits": [{"circuit": c, "out": o} for c, o in got.values()]}, open(out, "w"), indent=1)
        print("at least %d of %d in %d gates, from circuits %d to %d of %d of %d gates one input lower%s: %s splices tried, %d shapes found, %.0f s" % (
            k, n, O["gates"] + 2, first, min(first + count, len(O["circuits"])), len(O["circuits"]), O["gates"], "" if O["complete"] else " (NOT a complete list)", format(tried, ","), len(got), time.time() - t0))
