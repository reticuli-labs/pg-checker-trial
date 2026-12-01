#!/usr/bin/env python3
"""fan.py cnf N R S OUT.cnf [--twice] [--alive 0,1] [--no-two-once] [--lone-dead 0,1] [--no-collide] [--cube T:J:K]
fan.py count N R S [--twice] [--alive 0,1] [--no-two-once] [--lone-dead 0,1] [--no-collide] [--keys]
fan.py decode N R S SOLVER_OUTPUT [the same additions]

The question "is there a circuit of S gates for counting N inputs modulo 3, remainder R", with what is known about the
readers of an input written into the formula.

Why anything is known about them. Fix an input x to a value c. Every gate that reads x becomes a constant, a copy of its
other wire, or that wire's complement, and can be taken out: its readers read the other wire instead, with their tables
repaired. What is left computes the function on N-1 inputs with remainder R-c. So if that smaller function is known to need
S-2 gates, at most two gates read x. More: when exactly two do, neither becomes a constant at x = c, because a constant
gate takes its own readers out with it, a third gate. (Its only reader cannot be the other reader of x: that gate would
then be a function of x and one more wire, and the first gate would not be needed. And S-1 gates are not enough, by the
same count: every input would have one reader, the first gate would read two inputs and stand between them and the rest,
and one bit cannot tell apart the three functions that fixing two inputs gives.)

  --twice        every input is read by at most two gates.
  --alive C,...  for each listed value c: when two gates read an input, neither of them is a constant at input = c.
  --lone-dead C,...  for each listed value c: when ONE gate reads an input and is a constant at input = c, that gate has
                 exactly one reader. (The gate and its readers all go at input = c, and only two gates may go.)
  --no-collide   when two gates read an input, no gate reads both one of those two and that one's other wire. (Such a
                 gate is a function of the input and that wire. At input = 1 the reader is a copy of its other wire or
                 its complement, so the gate would read one wire twice and go as well, a third gate.)
  --no-two-once  no gate reads two inputs that are each read by no other gate. This one holds for every circuit of a
                 counting function on four or more inputs, of any size: everything else would see those two inputs only
                 through that gate's one bit, and fixing the two inputs gives three different functions of the rest.

Neither holds for circuits in general. Which of them holds for which (N, R, S) is an argument outside this file: see the
note beside it. The use is a question that is believed to have the answer no, where these make it a much smaller one.

`count` lists every circuit the formula has, one of each shape, as splice.py does for the plain formula. It is here for the
check that the additions lose nothing where they are known to hold: for N + R a multiple of 3 and S = 3N - 6, both fixings
need S - 2 gates, so --twice --alive 0,1 must give exactly the complete list.

Standard library and splice.py. `count` needs python-sat."""
import itertools, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import splice  # noqa: E402


def formula(n, r, s, twice=False, alive=(), cube=None, no_two_once=False, lone_dead=(), no_collide=False):
    nv, clauses, layout, target = splice.formula(n, r, s); clauses = list(clauses); sel, fn = layout["sel"], layout["fn"]

    def new():
        nonlocal nv
        nv += 1; return nv
    reads = [[None] * n for _ in range(s)]
    for g in range(s):
        for x in range(n):
            lits = [v for p, v in sel[g].items() if x in p]
            if not lits: continue
            v = new(); reads[g][x] = v
            clauses.append(tuple([-v] + lits))
            for l in lits: clauses.append((-l, v))
    if twice:
        for x in range(n):
            for trio in itertools.combinations([reads[g][x] for g in range(s) if reads[g][x]], 3): clauses.append(tuple(-v for v in trio))
    for c in alive:
        for x in range(n):
            for g in range(s):
                others = [reads[g2][x] for g2 in range(s) if g2 != g and reads[g2][x]]
                if not others: continue
                second = new(); clauses.append(tuple([-second] + others))          # some other gate reads x too
                for o in others: clauses.append((-o, second))
                for p, v in sel[g].items():
                    if x not in p: continue
                    # the gate's value is the table's bit 2a+b, a the first wire's value and b the second's
                    pair = ((2 * c, 2 * c + 1) if p[0] == x else (c, 2 + c))
                    u, w = fn[g][pair[0]], fn[g][pair[1]]
                    clauses.append((-v, -second, u, w)); clauses.append((-v, -second, -u, -w))
    if no_collide:
        for x in range(n):
            for g in range(s - 1):
                others = [reads[g2][x] for g2 in range(s) if g2 != g and reads[g2][x]]
                if not reads[g][x] or not others: continue
                second = new(); clauses.append(tuple([-second] + others))
                for o in others: clauses.append((-o, second))
                for p, v in sel[g].items():
                    if x not in p: continue
                    w = p[0] if p[1] == x else p[1]                                  # the reader's other wire
                    for g2 in range(g + 1, s):
                        clauses.append((-v, -second, -sel[g2][(w, n + g)]))
    if no_two_once:
        for g in range(s):
            for p, v in sel[g].items():
                if p[0] < n and p[1] < n:
                    clauses.append(tuple([-v] + [reads[g2][x] for x in p for g2 in range(s) if g2 != g and reads[g2][x]]))
    if lone_dead:
        succ = {}
        for g in range(s - 1):
            for g2 in range(g + 1, s):
                lits = [v for p, v in sel[g2].items() if n + g in p]
                if not lits: continue
                v = new(); succ[(g, g2)] = v
                for l in lits: clauses.append((-l, v))                               # only this direction is needed below
        for c in lone_dead:
            for x in range(n):
                for g in range(s - 1):
                    if not reads[g][x]: continue
                    others = [reads[g2][x] for g2 in range(s) if g2 != g and reads[g2][x]]
                    dead = new()                                                      # g is the only reader of x and is constant at x = c
                    for p, v in sel[g].items():
                        if x not in p: continue
                        pair = ((2 * c, 2 * c + 1) if p[0] == x else (c, 2 + c)); u, w = fn[g][pair[0]], fn[g][pair[1]]
                        clauses.append(tuple([-v, -u, -w, dead] + others)); clauses.append(tuple([-v, u, w, dead] + others))
                    for a, b in itertools.combinations([succ[(g, g2)] for g2 in range(g + 1, s) if (g, g2) in succ], 2): clauses.append((-dead, -a, -b))
    if cube:
        t, j, k = (int(z) for z in cube.split(":"))
        for b in range(4): clauses.append((fn[0][b],) if (t >> b) & 1 else (-fn[0][b],))
        if s > 1: clauses.append((sel[1][(j, k)],))
    return nv, clauses, layout, target


if __name__ == "__main__":
    argv = sys.argv; opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    n, r, s = int(argv[2]), int(argv[3]), int(argv[4]); twice = "--twice" in argv; alive = tuple(int(z) for z in opt("--alive", "").split(",") if z != "")
    lone = tuple(int(z) for z in opt("--lone-dead", "").split(",") if z != ""); nto = "--no-two-once" in argv
    flags = " ".join(a for a in argv[5:] if a.startswith("--") or a.replace(",", "").isdigit())
    nv, clauses, layout, target = formula(n, r, s, twice, alive, opt("--cube", None), nto, lone, "--no-collide" in argv)
    if argv[1] == "decode":
        # fan.py decode N R S SOLVER_OUTPUT [the same additions]: the circuit in a solver's "v" lines, evaluated on every input
        true = {int(z) for line in open(argv[5]) if line.startswith("v ") for z in line.split()[1:] if int(z) > 0}
        gates = splice.exact.decode(layout, true); ok = splice.wires_of(n, gates)[-1] == target
        print("A CIRCUIT of %d gates for (%d, %d); right on all %d inputs: %s" % (s, n, r, 1 << n, ok)); print(gates); sys.exit(0 if ok else 1)
    if argv[1] == "cnf":
        open(argv[5], "w").write("p cnf %d %d\n" % (nv, len(clauses)) + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
        print("%d variables, %d clauses: (%d, %d) in %d gates; additions: %s" % (nv, len(clauses), n, r, s, flags or "none"))
    else:
        from pysat.solvers import Cadical153
        shapes = {}; found = 0
        with Cadical153(bootstrap_with=clauses) as sat:
            while sat.solve():
                true = {v for v in sat.get_model() if v > 0}; gates = splice.exact.decode(layout, true); found += 1
                assert splice.wires_of(n, gates)[-1] == target
                shapes.setdefault(repr(splice.canonical(n, gates)), gates)
                keys = [v for i in range(s) for v in list(layout["sel"][i].values()) + layout["fn"][i]]
                sat.add_clause([-v if v in true else v for v in keys])
        print("(%d, %d) in %d gates; additions: %s: %d circuits, %d shapes" % (n, r, s, flags or "none", found, len(shapes)))
        if "--keys" in argv: print("\n".join(sorted(shapes)))
