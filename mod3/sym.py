#!/usr/bin/env python3
"""sym.py atlas MAXN [--find-seconds T] [--only-n N] [--splice-only N]   sizes of the symmetric functions on up to MAXN inputs,
                                                       bottom up; from N inputs on, STEP and SPLICE only, no solver
sym.py show                                            the table so far
sym.py take N V LIST_JSON                              put a complete list from elsewhere (a hosted run) into the table

The smallest circuits of two-input gates for functions that depend only on HOW MANY inputs are true. A function on n
inputs is written (n, v): bit j of v is its value when j inputs are true. Fixing an input to 0 leaves (n-1, v without
its top bit), fixing it to 1 leaves (n-1, v shifted down by one).

Two facts carry everything here. Both need the three functions that fixing TWO inputs leaves (to 00, to 01, to 11) to be
pairwise different, which the table checks for each function ("three apart").

  STEP    a circuit for f has at least two gates more than the larger of its two restrictions needs. (The first gate
          reads two inputs. If no other gate read either, the rest would see them through one bit. So one of them is read
          twice, and fixing it removes both readers.)
  SPLICE  if f has a circuit with EXACTLY two gates more than the restriction at input = c needs, then that circuit is a
          smallest circuit of the restriction with two gates spliced in that read the new input. So from the COMPLETE list
          of smallest circuits of the restriction, trying every splice either finds every such circuit of f, and then
          that is the complete list for f, or shows there is none, and then f needs one gate more.

So the table goes up from four inputs, where a solver lists everything: for each function the lower bound from STEP,
then SPLICE where a restriction's list is complete and its size is two below the bound, and otherwise a solver asked
for a circuit at each size from the bound up, for a limited time (a circuit found is evaluated on every input; a
size where the solver found none in the time is NOT a proof, and the table says "at most" there).

Functions that differ by negating every input, by negating the output, or both, have the same size and their circuits
map onto each other, so each is worked out once.

Needs python-sat for the lists at four inputs, and `cadical` on PATH for the timed questions. Writes out/atlas.json."""
import json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import splice  # noqa: E402

splice.FAMILY = "sym"
ATLAS = os.path.join(HERE, "out", "atlas.json")
full = lambda n: (1 << (n + 1)) - 1
rev = lambda n, v: sum(((v >> j) & 1) << (n - j) for j in range(n + 1))
r0 = lambda n, v: v & full(n - 1)
r1 = lambda n, v: v >> 1
constant = lambda n, v: v in (0, full(n))
three_apart = lambda n, v: n >= 2 and len({v & full(n - 2), (v >> 1) & full(n - 2), (v >> 2) & full(n - 2)}) == 3


def rep(n, v):
    """(the smallest of the four related functions, how v is got from it)."""
    return min((v, ""), (v ^ full(n), "c"), (rev(n, v), "r"), (rev(n, v) ^ full(n), "rc"))


def carry(n, gates, how):
    g = [tuple(x) for x in gates]
    if "r" in how: g = splice.dual(n, g)
    if "c" in how: g = g[:-1] + [(g[-1][0] ^ 15, g[-1][1], g[-1][2])]
    return g


def name(n, v):
    vals = [(v >> j) & 1 for j in range(n + 1)]
    for k in range(1, n + 1):
        if vals == [int(j >= k) for j in range(n + 1)]: return "at least %d of %d" % (k, n)
        if vals == [int(j == k) for j in range(n + 1)] and 0 < k < n: return "exactly %d of %d" % (k, n)
    if vals == [j % 2 for j in range(n + 1)]: return "odd number of %d" % n
    for r in range(3):
        if n >= 3 and vals == [int(j % 3 == r) for j in range(n + 1)]: return "count of %d is %d mod 3" % (n, r)
    return "values %s" % "".join(map(str, vals))


def load(): return json.load(open(ATLAS)) if os.path.exists(ATLAS) else {}
def save(A): json.dump(A, open(ATLAS + ".tmp", "w")); os.replace(ATLAS + ".tmp", ATLAS)


def entry(A, n, v):
    """What the table has for (n, v), with its circuits carried over from the related function it was worked out for."""
    if constant(n, v): return {"lo": 0, "hi": 0, "complete": True, "circuits": []}
    w, how = rep(n, v); e = A.get("%d:%d" % (n, w))
    if e is None: return None
    return dict(e, circuits=[carry(n, c, how) for c in e["circuits"]])


def find(n, v, s, seconds):
    """A circuit of s gates, or "none" (the solver's word), or "unknown" (time ran out)."""
    nv, clauses, layout, target = splice.formula(n, v, s)
    with tempfile.TemporaryDirectory() as work:
        cnf = os.path.join(work, "q.cnf"); open(cnf, "w").write("p cnf %d %d\n" % (nv, len(clauses)) + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
        p = subprocess.run(["cadical", "-q", "-t", str(seconds), cnf], capture_output=True, text=True)
    if p.returncode == 20: return "none"
    if p.returncode != 10: return "unknown"
    gates = splice.exact.decode(layout, {int(z) for line in p.stdout.split("\n") if line.startswith("v ") for z in line.split()[1:] if int(z) > 0})
    assert splice.wires_of(n, gates)[-1] == target, "the solver's circuit is wrong"
    return [list(g) for g in gates]


def work_out(A, n, w, seconds, log, splice_only=False):
    t0 = time.time()
    if n <= 4:                                                                   # everything by solver: sizes one at a time, then the whole list
        for s in range(1, 13):
            with tempfile.TemporaryDirectory() as work: C, complete, solved, _ = splice.all_smallest(n, w, s, 10 ** 9, work, None, "pysat", False)
            if C: return {"lo": s, "hi": s, "complete": complete, "circuits": C, "why": "a solver listed every circuit of %d gates and found none smaller" % s, "seconds": round(time.time() - t0, 1)}
        raise SystemExit("no circuit of 12 gates for (%d, %d)" % (n, w))
    sides = [(c, r, entry(A, n - 1, r)) for c, r in ((0, r0(n, w)), (1, r1(n, w)))]; assert all(e is not None for _, _, e in sides), "a restriction is not in the table yet"
    apart = three_apart(n, w)
    lo = max(e["lo"] for _, _, e in sides) + (2 if apart else 1); why = ["%d: the larger restriction needs %d, and %s" % (lo, lo - (2 if apart else 1), "two more by STEP" if apart else "one more (not three apart)")]
    circuits = None; complete = False
    while apart and circuits is None:
        tight = [(c, e) for c, r, e in sides if e["complete"] and e["lo"] == e["hi"] == lo - 2]
        if not tight: break
        c, e = tight[0]; found = {}; splice.extensions.tried = 0
        for d in e["circuits"]:
            for x in splice.extensions(n, [tuple(g) for g in d], w, c):
                gates, o = splice.build(n, [tuple(g) for g in d], x, c); assert len(gates) == lo and o == n + lo - 1 and splice.wires_of(n, gates)[o] == splice.target_mask(n, w)
                found.setdefault(repr(splice.canonical(n, gates, o)), [list(g) for g in gates])
        if found:
            circuits = list(found.values()); complete = True; why.append("SPLICE at input = %d: %d shapes from the %d smallest circuits of the restriction (%s splices), and that is all of them" % (c, len(found), len(e["circuits"]), format(splice.extensions.tried, ",")))
        else:
            why.append("no circuit of %d gates: SPLICE at input = %d, none from the complete list of %d (%s splices)" % (lo, c, len(e["circuits"]), format(splice.extensions.tried, ","))); lo += 1
    hi = lo if circuits else None; proven_none = []
    if circuits is None and splice_only: circuits = []; why.append("no solver was asked")
    elif circuits is None:
        circuits = []
        for s in range(lo, lo + 8):
            got = find(n, w, s, seconds)
            if got == "none" and s == lo and not proven_none: lo += 1; why.append("no circuit of %d gates: the solver's word, no proof kept" % s); continue
            if got == "unknown": why.append("%d gates: not decided in %d s" % (s, seconds)); continue
            if got == "none": why.append("%d gates: none, the solver's word (after an undecided size, so not a bound)" % s); continue
            hi = s; circuits = [got]; why.append("a circuit of %d gates, found by solver" % s); break
    log("   " + "; ".join(why))
    return {"lo": lo, "hi": hi, "complete": complete, "circuits": circuits, "why": why, "seconds": round(time.time() - t0, 1)}


def show(A, ns=None):
    for key in sorted(A, key=lambda k: tuple(map(int, k.split(":")))):
        n, w = map(int, key.split(":")); e = A[key]
        if ns and n not in ns: continue
        others = sorted({name(n, x) for x in (w, w ^ full(n), rev(n, w), rev(n, w) ^ full(n))} - {name(n, w)})
        size = "%d" % e["lo"] if e["lo"] == e["hi"] else "%d to %s" % (e["lo"], e["hi"] if e["hi"] else "?")
        print("%-28s %-9s %s%s" % (name(n, w), size, ("ALL %d shapes" % len(e["circuits"])) if e["complete"] else "", ("   also: " + ", ".join(others[:3])) if others else ""))


if __name__ == "__main__":
    argv = sys.argv; opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d; A = load()
    if argv[1] == "show": show(A)
    elif argv[1] == "take":
        n, v, L = int(argv[2]), int(argv[3]), json.load(open(argv[4])); w, how = rep(n, v)
        fam = L.get("family", "mod3"); named = {"sym": v, "thr": sum(1 << j for j in range(n + 1) if j >= L["r"]), "mod3": sum(1 << j for j in range(n + 1) if j % 3 == L["r"])}[fam]
        assert L["complete"] and L.get("certified") and L["n"] == n and named == v, "the list is not a complete, certified list for (%d, %d)" % (n, v); s = L["gates"]
        for c in L["circuits"]: assert len(c) == s and splice.wires_of(n, [tuple(g) for g in c])[-1] == splice.target_mask(n, v)
        L["circuits"] = [[list(g) for g in carry(n, c, how)] for c in L["circuits"]]      # to the function the table names; the four are carried onto each other
        for c in L["circuits"]: assert splice.wires_of(n, [tuple(g) for g in c])[-1] == splice.target_mask(n, w)
        e = A.get("%d:%d" % (n, w)); assert e is not None and e["lo"] == s == e["hi"], "the table must already know that %d gates is the smallest size: %s" % (s, e and (e["lo"], e["hi"]))
        A["%d:%d" % (n, w)] = {"lo": s, "hi": s, "complete": True, "circuits": L["circuits"],
                               "why": (e["why"] if e else []) + ["every circuit of %d gates, from a solver with replayed proofs (%s)" % (s, os.path.basename(argv[4]))]}
        save(A); show(A, {n})
    else:
        assert argv[1] == "atlas"; top = int(argv[2]); seconds = int(opt("--find-seconds", "60")); only = int(opt("--only-n", "0"))
        for n in range(2, top + 1):
            if only and n != only: continue
            for w in sorted({rep(n, v)[0] for v in range(1 << (n + 1)) if not constant(n, v)}):
                key = "%d:%d" % (n, w)
                if key in A: continue
                print("%s ..." % name(n, w), flush=True)
                A[key] = work_out(A, n, w, seconds, lambda m: print(m, flush=True), "--splice-only" in argv and n >= int(opt("--splice-only", "0"))); save(A)
                e = A[key]; print("   => %s gates%s, %.0f s" % (e["lo"] if e["lo"] == e["hi"] else "%d to %s" % (e["lo"], e["hi"]), ", all %d shapes" % len(e["circuits"]) if e["complete"] else "", e["seconds"]), flush=True)
        show(A)
