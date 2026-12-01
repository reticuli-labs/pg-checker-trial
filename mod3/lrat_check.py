#!/usr/bin/env python3
"""lrat_check.py FORMULA.cnf PROOF.lrat

Checks a proof that a formula has no solution. It shares no code with the solver that wrote the proof, and it knows nothing
about circuits: it reads a formula in DIMACS form and a proof in the text form of LRAT, and replays the proof.

A proof is a list of steps. A step either deletes clauses, or adds a clause and names the earlier clauses ("hints") that
justify it. To check an added clause, suppose every one of its literals false and go through the hints in order: each hint
must, under what is known so far, have all its literals false but one, which then becomes true, or have all of them false,
which is the contradiction that justifies the step. A step whose hints do not end in a contradiction is refused, and so is a
hint that names a clause that does not exist or that proves nothing at its place. The proof is accepted only if it adds the
empty clause. Steps of the kind that need more than this (a negative hint) are refused: none is needed here.

Prints one line and exits 0 only for an accepted proof. Standard library only."""
import sys


def read_cnf(path):
    clauses = {}; n = 0; declared = None; cur = []
    for line in open(path):
        if line.startswith("c"): continue
        if line.startswith("p"):
            declared = int(line.split()[3]); continue
        for tok in line.split():
            v = int(tok)
            if v == 0:
                n += 1; clauses[n] = tuple(cur); cur = []
            else: cur.append(v)
    assert declared == n and not cur, ("the formula's header and its clauses disagree", declared, n)
    return clauses


def check(cnf_path, proof_path):
    db = read_cnf(cnf_path); original = len(db); added = deleted = 0; done = False
    for no, line in enumerate(open(proof_path), 1):
        tok = line.split()
        if not tok: continue
        if tok[1] == "d":
            for h in tok[2:-1]:
                db.pop(int(h), None); deleted += 1
            continue
        cid = int(tok[0]); z = tok.index("0", 1)
        lits = [int(v) for v in tok[1:z]]; hints = [int(v) for v in tok[z + 1:-1]]
        assert tok[-1] == "0" and cid not in db, ("a malformed step", no)
        true = {-l for l in lits}                                     # what is known: every literal of the clause is false
        assert not any(-l in true for l in true), ("a step adds a clause that holds a literal and its negation", no)
        conflict = False
        for h in hints:
            assert h > 0, ("a step needs a kind of check this program refuses", no)
            c = db.get(h); assert c is not None, ("a hint names a clause that is not there", no, h)
            open_lit = None; useless = False
            for l in c:
                if l in true: useless = True; break                  # the hint is already satisfied
                if -l in true: continue                               # this literal is false
                if open_lit is not None and open_lit != l: useless = True; break   # two literals still open
                open_lit = l
            assert not useless, ("a hint proves nothing at its place", no, h)
            if open_lit is None: conflict = True; break
            true.add(open_lit)
        assert conflict, ("the hints of a step do not end in a contradiction", no)
        db[cid] = tuple(lits); added += 1
        if not lits: done = True; break
    assert done, "the proof never adds the empty clause"
    return original, added, deleted


if __name__ == "__main__":
    o, a, d = check(sys.argv[1], sys.argv[2])
    print("ACCEPTED: the formula of %d clauses has no solution; %d proof steps replayed, %d deletions" % (o, a, d))
