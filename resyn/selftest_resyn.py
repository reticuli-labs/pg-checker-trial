#!/usr/bin/env python3
"""selftest_resyn.py WORK_DIR OUT_JSON

Checks resyn.py's formula against counting. For small functions and small random pools it lists EVERY circuit of one or two
new gates over the inputs and the pool, with the pool gates each one rests on, and so knows for every size whether a circuit
of at most that size exists with at most R new gates. The formula must say the same: for each size and R, "some R' from 1
to R has a circuit" exactly when counting finds one. It also checks that a circuit the formula gives is right and within
the size, which resyn.one() asserts for itself. Runs `cadical`. Deterministic: the pools come from a fixed seed."""
import itertools, json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import exact, resyn  # noqa: E402

work, out = sys.argv[1], sys.argv[2]; os.makedirs(work, exist_ok=True); rnd = random.Random(20261201); wrong = 0; asked = 0; cases = []


def cone(n, pool, wires_read):
    need = set()
    def take(w):
        if n <= w < n + len(pool) and w not in need:
            need.add(w); take(pool[w - n][1]); take(pool[w - n][2])
    for w in wires_read: take(w)
    return len(need)


def counting(n, pool, cols, target, R):
    """best[r] = the fewest pool gates under a circuit of exactly r new gates that ends on the target, or None."""
    W = n + len(pool); rows = 1 << n; best = {}
    def go(cols_now, read, r):
        if r > 0 and cols_now[-1] == target:
            c = cone(n, pool, [w for w in read if w < W] ); best[r] = c if best.get(r) is None else min(best[r], c)
        if r == R: return
        for a, b in itertools.combinations(range(len(cols_now)), 2):
            for table in range(16):
                col = tuple((table >> (2 * cols_now[a][x] + cols_now[b][x])) & 1 for x in range(rows))
                go(cols_now + [col], read + [a, b], r + 1)
    go(list(cols), [], 0)
    return best


def sat(pools_json, name, size, r):
    n, pool, wires, target, rows, spec = resyn.problem(pools_json, name)
    if size - r < 0: return False
    nv, clauses, layout, u = resyn.encode(n, pool, wires, target, rows, r, size)
    cnf = os.path.join(work, "t.cnf"); open(cnf, "w").write(exact.dimacs(nv, clauses, ["selftest"]))
    p = subprocess.run(["cadical", "-q", cnf], capture_output=True, text=True); assert p.returncode in (10, 20), p.returncode
    if p.returncode == 10:
        true_vars = {int(v) for line in p.stdout.split("\n") if line.startswith("v ") for v in line.split()[1:] if int(v) > 0}
        new_gates = exact.decode(layout, true_vars); gates, o, from_pool = resyn.assemble(n, pool, new_gates)
        assert resyn.evaluate(n, gates, o) == [resyn.spec_value(spec, x, n) for x in range(rows)] and len(gates) <= size and len(new_gates) == r, "a circuit the formula gave is wrong or too large"
    return p.returncode == 10


SPECS = [(3, {"kind": "at_least", "k": 2}), (3, {"kind": "exactly", "k": 1}), (3, {"kind": "at_least", "k": 1}), (4, {"kind": "at_least", "k": 2}), (4, {"kind": "exactly", "k": 2}), (4, {"kind": "at_least", "k": 3})]
pools = {}
for n, spec in SPECS:
    for trial in range(4):
        pool = []; m = rnd.choice([2, 3, 4, 5])
        for k in range(m):
            a, b = rnd.sample(range(n + k), 2); pool.append([rnd.choice([1, 2, 4, 6, 7, 8, 9, 11, 13, 14]), min(a, b), max(a, b)])
        pools["n%d_%s%d_t%d" % (n, spec["kind"], spec["k"], trial)] = {"n": n, "spec": spec, "pool": pool}
# Pools that hold most of a real circuit, so that taking gates from the pool is what decides the answer: for each function
# a smallest circuit over the inputs alone is asked of the solver, and the pool is that circuit without its last gate, or
# without its last two, among gates that have nothing to do with it.
for n, spec in SPECS:
    rows = 1 << n; ins = [sum(1 << t for t in range(rows) if (t >> j) & 1) for j in range(n)]; target = sum(1 << x for x in range(rows) if resyn.spec_value(spec, x, n))
    for r in range(1, 9):
        nv, clauses, layout = exact.encode(ins, target, rows, r); cnf = os.path.join(work, "min.cnf"); open(cnf, "w").write(exact.dimacs(nv, clauses, ["a smallest circuit"]))
        q = subprocess.run(["cadical", "-q", cnf], capture_output=True, text=True)
        if q.returncode == 10:
            real = exact.decode(layout, {int(v) for line in q.stdout.split("\n") if line.startswith("v ") for v in line.split()[1:] if int(v) > 0}); break
    for drop in (1, 2):
        if len(real) <= drop: continue
        kept = [list(g) for g in real[:-drop]]; pool = list(kept)
        for k in range(2):                                                      # two gates that have nothing to do with it, after the real ones
            a, b = rnd.sample(range(n + len(pool)), 2); pool.append([rnd.choice([1, 2, 4, 6, 7, 8, 9, 11, 13, 14]), min(a, b), max(a, b)])
        pools["n%d_%s%d_real%d_less%d" % (n, spec["kind"], spec["k"], len(real), drop)] = {"n": n, "spec": spec, "pool": pool}
pj = os.path.join(work, "pools.json"); json.dump(pools, open(pj, "w"))
for name, P in pools.items():
    n, pool, wires, target, rows, spec = resyn.problem(pj, name); cols = [tuple((w >> t) & 1 for t in range(rows)) for w in wires]; tcol = tuple((target >> t) & 1 for t in range(rows))
    R = 2; best = counting(n, pool, cols, tcol, R); agree = True
    for size in range(1, len(pool) + R + 1):
        for r in range(1, R + 1):
            by_count = any(best.get(r2) is not None and best[r2] + r2 <= size for r2 in range(1, r + 1))
            by_formula = any(sat(pj, name, size, r2) for r2 in range(1, r + 1)); asked += 1
            if by_count != by_formula: agree = False; wrong += 1; print("WRONG", name, "size", size, "new gates up to", r, "counting", by_count, "formula", by_formula)
    cases.append({"name": name, "pool": pool, "fewest_pool_gates_by_new_gates": {str(k): v for k, v in sorted(best.items())}, "agree": agree})
    print("%-5s %-22s pool of %d; fewest pool gates under 1, 2 new gates: %s" % ("ok" if agree else "WRONG", name, len(pool), [best.get(1), best.get(2)]), flush=True)
json.dump({"questions": asked, "wrong": wrong, "cases": cases}, open(out, "w"), indent=1)
print("%d questions, %d wrong; cases with a circuit: %d of %d; cases where the circuit needs gates of the pool: %d" % (asked, wrong, sum(1 for c in cases if c["fewest_pool_gates_by_new_gates"]), len(cases),
      sum(1 for c in cases if any(v for v in c["fewest_pool_gates_by_new_gates"].values()))))
sys.exit(1 if wrong else 0)
