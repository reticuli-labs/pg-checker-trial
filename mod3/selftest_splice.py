#!/usr/bin/env python3
"""selftest_splice.py OUT_DIR

Checks splice.py's parts against things that are known another way. OUT_DIR holds the lists that `splice.py opt` wrote
(opt_<n>_<r>.json). Each list is complete: the solver said there is no further circuit.

  1. The canonical form: for every circuit of the lists, and four random renamings of its inputs, the fast form is the
     same for all, and two circuits get the same fast form exactly when trying every renaming says they are one shape.
  2. Restriction: every circuit of a list, with any one input fixed to 0 or to 1, is the right function of one input
     fewer, and when it has the smallest size it is on the solver's list for that function.
  3. The splice against the solver, on every case of three to five inputs where a function needs exactly two gates more
     than one of its restrictions: the shapes that splicing gives are exactly the shapes on the solver's complete list.
     That is the claim the whole method rests on, checked where it can be checked.

Prints a line a check and exits 1 if any is wrong."""
import itertools, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import splice  # noqa: E402

D = sys.argv[1]; wrong = 0
SIZE = {(2, 0): 1, (2, 1): 1, (2, 2): 1, (3, 0): 3, (3, 1): 4, (3, 2): 4, (4, 0): 7, (4, 1): 7, (4, 2): 6, (5, 0): 10, (5, 1): 9, (5, 2): 10}


def said(good, label, note=""):
    global wrong
    wrong += not good; print("%-5s %-92s %s" % ("ok" if good else "WRONG", label, note), flush=True)


def load(n, r):
    p = os.path.join(D, "opt_%d_%d.json" % (n, r))
    return json.load(open(p)) if os.path.exists(p) else None


lists = {(n, r): load(n, r) for (n, r) in SIZE}; lists = {k: v for k, v in lists.items() if v}
for (n, r), O in sorted(lists.items()): said(O["complete"] and O["gates"] == SIZE[(n, r)], "the list for %d inputs, remainder %d: complete, %d gates" % (n, r, O["gates"]), "%d shapes" % O["shapes"])

# 1. the canonical form
slow = lambda n, g, o=None: min(splice.shape(n, g, o, p) for p in itertools.permutations(range(n)))
rnd = random.Random(7)
for (n, r), O in sorted(lists.items()):
    if n > 5: continue
    cs = [[tuple(x) for x in c] for c in O["circuits"]]; bad = 0; tried = 0
    for g in cs:
        a = splice.canonical(n, g)
        for _ in range(4):
            perm = list(range(n)); rnd.shuffle(perm); g2 = [(t, perm[x] if x < n else x, perm[y] if y < n else y) for t, x, y in g]
            tried += 1; bad += splice.canonical(n, g2) != a
    fast = [repr(splice.canonical(n, g)) for g in cs]; every = [repr(slow(n, g)) for g in cs]
    same_classes = all((fast[i] == fast[j]) == (every[i] == every[j]) for i in range(len(cs)) for j in range(i))
    said(bad == 0 and same_classes, "canonical form, %d inputs remainder %d: unchanged by renaming, and it tells shapes apart as every renaming does" % (n, r), "%d renamings, %d shapes" % (tried, len(set(fast))))

# 2. restriction
for (n, r), O in sorted(lists.items()):
    if n < 3: continue
    bad = 0; tried = 0; on_list = 0
    for c in O["circuits"]:
        g = [tuple(x) for x in c]
        for v in range(n):
            for cc in (0, 1):
                r2 = (r - cc) % 3; res = splice.restrict(n, g, n + len(g) - 1, v, cc); tried += 1
                if res is None or splice.wires_of(n - 1, res[0])[res[1]] != splice.target_mask(n - 1, r2) or len(res[0]) < SIZE[(n - 1, r2)]: bad += 1; continue
                if len(res[0]) == SIZE[(n - 1, r2)] and (n - 1, r2) in lists:
                    if repr(splice.canonical(n - 1, res[0], res[1])) in set(lists[(n - 1, r2)]["shape_keys"]): on_list += 1
                    else: bad += 1
    said(bad == 0, "restriction, %d inputs remainder %d: right, never smaller than the smallest, and on the list when smallest" % (n, r), "%d restrictions, %d of smallest size" % (tried, on_list))

# 3. the splice against the solver
for (n, r) in sorted(lists):
    for cc in (0, 1):
        r2 = (r - cc) % 3
        if n < 3 or (n - 1, r2) not in lists or SIZE[(n, r)] != SIZE[(n - 1, r2)] + 2: continue
        got = set(); splice.extensions.tried = 0
        for c in lists[(n - 1, r2)]["circuits"]:
            d = [tuple(x) for x in c]
            for e in splice.extensions(n, d, r, cc):
                gates, o = splice.build(n, d, e, cc); assert splice.wires_of(n, gates)[o] == splice.target_mask(n, r)
                got.add(repr(splice.canonical(n, gates, o)))
        want = set(lists[(n, r)]["shape_keys"])
        said(got == want, "splice, %d inputs remainder %d from %d inputs remainder %d (the input fixed to %d): the solver's shapes exactly" % (n, r, n - 1, r2, cc),
             "%d shapes, %s splices tried%s" % (len(got), format(splice.extensions.tried, ","), "" if got == want else "; missing %d, extra %d" % (len(want - got), len(got - want))))
print("%d wrong" % wrong); sys.exit(1 if wrong else 0)
