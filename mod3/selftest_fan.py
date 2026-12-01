#!/usr/bin/env python3
"""selftest_fan.py

Does each addition of fan.py say in clauses what it says in words? For circuits LARGER than the smallest, none of the
additions is a theorem, so some circuits break each of them. This lists every circuit of the plain formula, decides for
each circuit by plain code here whether it keeps the rule, and asks that the formula with the addition has exactly the
circuits that keep it: none lost, none let through. A case where no circuit breaks the rule proves nothing about that
rule and is reported as such, and the run fails if a rule is never broken in any case.

Needs python-sat. Runs nothing but the solver inside this process."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fan, splice  # noqa: E402
from pysat.solvers import Cadical153  # noqa: E402


def circuits(n, r, s, **kw):
    nv, clauses, layout, target = fan.formula(n, r, s, **kw); out = set()
    with Cadical153(bootstrap_with=clauses) as sat:
        while sat.solve():
            true = {v for v in sat.get_model() if v > 0}; gates = splice.exact.decode(layout, true)
            assert splice.wires_of(n, gates)[-1] == target
            out.add(tuple(gates))
            keys = [v for i in range(s) for v in list(layout["sel"][i].values()) + layout["fn"][i]]
            sat.add_clause([-v if v in true else v for v in keys])
    return out


def readers(n, gates, wire): return [g for g, (t, a, b) in enumerate(gates) if wire in (a, b)]


def constant_at(gates, g, x, c):
    t, a, b = gates[g]; bit = lambda i: (t >> i) & 1
    return bit(2 * c) == bit(2 * c + 1) if a == x else bit(c) == bit(2 + c)


RULES = {
    "twice": (dict(twice=True), lambda n, G: all(len(readers(n, G, x)) <= 2 for x in range(n))),
    "alive 0": (dict(alive=(0,)), lambda n, G: all(not constant_at(G, g, x, 0) for x in range(n) if len(readers(n, G, x)) >= 2 for g in readers(n, G, x))),
    "alive 1": (dict(alive=(1,)), lambda n, G: all(not constant_at(G, g, x, 1) for x in range(n) if len(readers(n, G, x)) >= 2 for g in readers(n, G, x))),
    "lone-dead 0": (dict(lone_dead=(0,)), lambda n, G: all(len(readers(n, G, n + g)) <= 1 for x in range(n) if len(readers(n, G, x)) == 1 for g in readers(n, G, x) if g < len(G) - 1 and constant_at(G, g, x, 0))),
    "lone-dead 1": (dict(lone_dead=(1,)), lambda n, G: all(len(readers(n, G, n + g)) <= 1 for x in range(n) if len(readers(n, G, x)) == 1 for g in readers(n, G, x) if g < len(G) - 1 and constant_at(G, g, x, 1))),
    "no-collide": (dict(no_collide=True), lambda n, G: not any((n + g in (a2, b2)) and ((b if a == x else a) in (a2, b2)) for x in range(n) if len(readers(n, G, x)) >= 2
                                                              for g in readers(n, G, x) for (t, a, b) in [G[g]] for (t2, a2, b2) in G[g + 1:])),
    "no-two-once": (dict(no_two_once=True), lambda n, G: not any(a < n and b < n and len(readers(n, G, a)) == 1 and len(readers(n, G, b)) == 1 for t, a, b in G)),
}

# Two of the rules are never broken by a circuit of a counting function in these small cases, so they are tested on other
# functions, by swapping the target for the length of one case. The formula's clause that the inputs are used in order was
# written for functions that do not change when inputs are renamed. Here it only makes both lists shorter in the same way.
OTHER = {
    "and of two, xor a third": (3, lambda x: (x[0] & x[1]) ^ x[2]),
    "a shared and": (4, lambda x: ((x[0] & x[1]) & x[2]) ^ ((x[0] & x[1]) | x[3])),
    "a shared and that reads one input alone": (3, lambda x: ((x[0] & x[1]) & x[2]) ^ ((x[0] & x[1]) | (x[1] ^ x[2]))),
}
real_target = splice.target_mask
bad = 0; broken_somewhere = {k: 0 for k in RULES}
CASES = [((3, 0, 4), None), ((3, 1, 5), None), ((3, 2, 5), None), ((4, 2, 7), None), ((3, 0, 2), "and of two, xor a third"), ((3, 0, 3), "and of two, xor a third"),
         ((4, 0, 4), "a shared and"), ((3, 0, 4), "a shared and that reads one input alone"), ((3, 0, 5), "a shared and that reads one input alone")]
for (n, r, s), other in CASES:
    if other:
        nn, f = OTHER[other]; assert nn == n
        splice.target_mask = lambda n_, r_, f=f: sum(1 << t for t in range(1 << n_) if f([(t >> i) & 1 for i in range(n_)]))
        print("-- the target is now: %s" % other)
    else: splice.target_mask = real_target
    plain = circuits(n, r, s)
    for name, (kw, keeps) in RULES.items():
        want = {G for G in plain if keeps(n, G)}; got = circuits(n, r, s, **kw); broken_somewhere[name] += len(plain) - len(want)
        ok = got == want; bad += not ok
        print("%s  (%d, %d) in %d gates, %-12s %5d circuits, %5d keep the rule, the formula has %5d%s" % ("ok  " if ok else "FAIL", n, r, s, name + ":", len(plain), len(want), len(got),
              "" if len(want) < len(plain) else "   (no circuit breaks it here: this line proves nothing)"), flush=True)
splice.target_mask = real_target
never = [k for k, v in broken_somewhere.items() if v == 0]
print("rules never broken in any case, and so untested:", never or "none")
sys.exit(1 if bad or never else 0)
