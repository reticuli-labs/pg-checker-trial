#!/usr/bin/env python3
"""resyn.py POOLS_JSON NAME SIZE R WORK_DIR OUT_JSON [--cube I/N] [--seconds S] [--memory-mib M]

One question about a known circuit, asked of a SAT solver: is there a circuit of at most SIZE gates for the same function
that is made of gates of the known circuit, as many of them as it likes within the size, and exactly R gates of its own?

The known circuit's gates are the POOL. A pool gate may be used only together with the pool gates it reads, so what is
taken from the pool is a circuit by itself. The R new gates may read any input, any pool gate and any earlier new gate,
and each may be any function of two wires. The last new gate must be the function on every input. The pool gates that the
new gates read, with all the pool gates those rest on, are counted, and that count plus R may not exceed SIZE.

"No" for every R' from 1 to R means: every circuit of at most SIZE gates for this function has more than R gates that are
not gates of the pool. The question says nothing of circuits that share less with the pool than that.

The formula is exact.py's (the gates' pairs, tables and values, with its four additions, see there), and on top of it:

  u_g              for every pool gate g: "g is counted"
  sel -> u_g       a new gate that reads g counts it
  u_g -> u_h       for every pool gate h that g reads
  at most SIZE - R of the u_g are true (a sequential counter)

The four additions lose no circuit here either: each of them changes or removes new gates only, and never makes a new gate
read a pool gate it did not read. So a circuit they remove has a twin with no more new gates and no more counted pool
gates, and asking every R' from 1 finds it.

--cube I/N splits the question into N parts by the pair of wires the first new gate reads, and asks part I (from 0). All N
parts together are the whole question.

If the solver says there is no such circuit it is run a second time and writes a proof, and lrat_check.py replays the
proof. If it gives a circuit, the circuit is put together (the counted pool gates, renumbered, then the new gates) and
evaluated on every input by a few lines that share nothing with the formula. Runs `cadical`. Writes into WORK_DIR and
OUT_JSON."""
import hashlib, json, os, resource, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exact, lrat_check  # noqa: E402


def spec_value(spec, x, n):
    """The function on the input x (bit i of x is input i), from its description and nothing else."""
    ones = bin(x).count("1")
    if spec["kind"] == "at_least": return int(ones >= spec["k"])
    if spec["kind"] == "exactly": return int(ones == spec["k"])
    if spec["kind"] == "table": return int(spec["bits"][x])                     # a function given by its table: the character at x
    raise AssertionError(spec)


def evaluate(n, gates, out):
    """The function a circuit computes at wire `out`, as a list over all inputs. Wires 0..n-1 are the inputs."""
    res = []
    for x in range(1 << n):
        w = [(x >> i) & 1 for i in range(n)]
        for table, a, b in gates: w.append((table >> (2 * w[a] + w[b])) & 1)
        res.append(w[out])
    return res


def problem(pools_json, name):
    """(n, pool gates, given wires as row masks, target as a row mask, rows, spec)."""
    P = json.load(open(pools_json))[name]; n = P["n"]; pool = [tuple(g) for g in P["pool"]]; rows = 1 << n
    cols = [[(x >> i) & 1 for x in range(rows)] for i in range(n)]
    for k, (table, a, b) in enumerate(pool):
        assert a < n + k and b < n + k and a != b, "the pool is not in order"
        cols.append([(table >> (2 * cols[a][x] + cols[b][x])) & 1 for x in range(rows)])
    mask = lambda col: sum(1 << t for t in range(rows) if col[t])
    target = sum(1 << x for x in range(rows) if spec_value(P["spec"], x, n))
    return n, pool, [mask(c) for c in cols], target, rows, P["spec"]


def at_most(lits, k, new):
    """Clauses that say at most k of the literals are true (Sinz's sequential counter). k may be 0 or more."""
    if k >= len(lits): return []
    if k == 0: return [(-l,) for l in lits]
    s = [[new() for _ in range(k)] for _ in lits]; cl = []
    for i, l in enumerate(lits):
        cl.append((-l, s[i][0]))
        if i > 0:
            for j in range(k): cl.append((-s[i - 1][j], s[i][j]))
            for j in range(1, k): cl.append((-l, -s[i - 1][j - 1], s[i][j]))
            cl.append((-l, -s[i - 1][k - 1]))
    return cl


def encode(n_inputs, pool, wires, target, rows, r, size, cube=None):
    """(number of variables, clauses, layout, used variables). `cube` is (i, parts) or None."""
    n, clauses, layout = exact.encode(wires, target, rows, r)
    count = [n]

    def new():
        count[0] += 1; return count[0]
    extra = []; u = [new() for _ in pool]
    for i in range(r):
        for (j, k), s in layout["sel"][i].items():
            for w in (j, k):
                if n_inputs <= w < n_inputs + len(pool): extra.append((-s, u[w - n_inputs]))
    for g, (table, a, b) in enumerate(pool):
        for w in (a, b):
            if w >= n_inputs: extra.append((-u[g], u[w - n_inputs]))
    assert size - r >= 0, "more new gates than the size allows"
    extra += at_most(u, size - r, new)
    if cube is not None:
        i, parts = cube; first = sorted(layout["sel"][0].items(), key=lambda kv: kv[1]); assert 0 <= i < parts <= len(first)
        mine = [s for idx, (p, s) in enumerate(first) if idx % parts == i]
        extra.append(tuple(sorted(mine)))                                       # the first new gate reads one of this part's pairs
    return count[0], list(clauses) + sorted(set(tuple(c) for c in extra), key=lambda c: (len(c), [abs(l) for l in c], c)), layout, u


def assemble(n_inputs, pool, new_gates):
    """The circuit a model describes: the pool gates the new gates rest on, renumbered, then the new gates.
    Returns (gates, output wire, how many pool gates are in it)."""
    W = n_inputs + len(pool); need = set()

    def take(w):
        if n_inputs <= w < W and w not in need:
            need.add(w); take(pool[w - n_inputs][1]); take(pool[w - n_inputs][2])
    for table, a, b in new_gates: take(a); take(b)
    order = sorted(need); place = {w: w for w in range(n_inputs)}
    for idx, w in enumerate(order): place[w] = n_inputs + idx
    for i in range(len(new_gates)): place[W + i] = n_inputs + len(order) + i
    gates = [(pool[w - n_inputs][0], place[pool[w - n_inputs][1]], place[pool[w - n_inputs][2]]) for w in order]
    gates += [(table, place[a], place[b]) for table, a, b in new_gates]
    return gates, n_inputs + len(gates) - 1, len(order)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""): h.update(block)
    return h.hexdigest()


def one(pools_json, name, size, r, work, seconds, mib, cube=None, proof_wanted=True):
    n_inputs, pool, wires, target, rows, spec = problem(pools_json, name)
    nv, clauses, layout, u = encode(n_inputs, pool, wires, target, rows, r, size, cube)
    tag = "%s_size%d_r%d%s" % (name, size, r, "" if cube is None else "_cube%dof%d" % cube)
    stem = os.path.join(work, tag); cnf, proof, log = stem + ".cnf", stem + ".lrat", stem + ".log"
    open(cnf, "w").write(exact.dimacs(nv, clauses, ["resyn.py %s size %d new gates %d%s" % (name, size, r, "" if cube is None else " part %d of %d" % cube)]))
    row = {"name": name, "size": size, "new_gates": r, "pool_gates": len(pool), "pool_allowed": size - r, "rows": rows, "variables": nv, "clauses": len(clauses), "formula_sha256": sha(cnf)}
    if cube is not None: row["cube"] = list(cube)
    limit = lambda: resource.setrlimit(resource.RLIMIT_AS, (mib << 20, mib << 20))
    t0 = time.time()
    p = subprocess.run(["cadical", "-t", str(seconds), cnf], capture_output=True, text=True, preexec_fn=limit)
    row["solver_seconds"] = round(time.time() - t0, 1); open(log, "w").write(p.stdout + p.stderr)
    if p.returncode == 20 and proof_wanted:
        t0 = time.time()
        p = subprocess.run(["cadical", "--lrat=true", "--binary=false", cnf, proof], capture_output=True, text=True, preexec_fn=limit)
        row["solver_seconds_with_proof"] = round(time.time() - t0, 1); open(log, "a").write(p.stdout + p.stderr)
        assert p.returncode == 20, ("the second run of the solver did not say the same", p.returncode)
        t1 = time.time(); o, a, d = lrat_check.check(cnf, proof)                 # raises unless the proof is accepted
        row.update(verdict="none", proof_steps=a, proof_bytes=os.path.getsize(proof), proof_sha256=sha(proof), check_seconds=round(time.time() - t1, 1))
        os.remove(proof)
    elif p.returncode == 20: row.update(verdict="none", proof_steps=None)
    elif p.returncode == 10:
        true_vars = {int(v) for line in p.stdout.split("\n") if line.startswith("v ") for v in line.split()[1:] if int(v) > 0}
        new_gates = exact.decode(layout, true_vars); assert exact.right(wires, target, rows, new_gates), "the solver's new gates are wrong"
        gates, out, from_pool = assemble(n_inputs, pool, new_gates)
        got = evaluate(n_inputs, gates, out); want = [spec_value(spec, x, n_inputs) for x in range(rows)]
        assert got == want, "the assembled circuit is wrong on %d inputs" % sum(a != b for a, b in zip(got, want))
        assert len(gates) <= size and from_pool <= size - r, ("the circuit is larger than was asked", len(gates), from_pool)
        row.update(verdict="found", gates_total=len(gates), from_pool=from_pool, circuit=[list(g) for g in gates], output_wire=out)
    else:
        row.update(verdict="no verdict", solver_exit=p.returncode, limit_seconds=seconds, limit_mib=mib)
    return row


def main(argv):
    opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    args = [a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and not argv[i - 1] in ("--cube", "--seconds", "--memory-mib")]
    pools, name, size, r, work, out = args[0], args[1], int(args[2]), int(args[3]), args[4], args[5]
    cube = tuple(int(x) for x in opt("--cube", "").split("/")) if "--cube" in argv else None
    os.makedirs(work, exist_ok=True)
    version = subprocess.run(["cadical", "--version"], capture_output=True, text=True).stdout.strip()
    row = one(pools, name, size, r, work, int(opt("--seconds", "3600")), int(opt("--memory-mib", "8192")), cube, "--no-proof" not in argv)
    print(json.dumps({k: v for k, v in row.items() if k != "circuit"}), flush=True)
    if row["verdict"] == "found": print("CIRCUIT", json.dumps(row["circuit"]), "read at wire", row["output_wire"], flush=True)
    json.dump({"solver": "CaDiCaL " + version, "pools_sha256": sha(pools), "run": row}, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv)
