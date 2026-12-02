#!/usr/bin/env python3
"""six_search.py V MINUTES OUT_JSON [--procs P] [--start G] [--per-size SECONDS]

The smallest circuit of two-input gates that a random search finds for the function of six inputs whose value depends
only on how many inputs are true: bit j of V is its value when j inputs are true.

It runs ./evolve_sym (see evolve_sym.c) at a size, P processes side by side with different seeds, again and again until
one finds a circuit or SECONDS have passed at that size. A circuit found is evaluated here on all 64 inputs by code that
shares nothing with the search. Then the size is set one below the circuit's gates and it goes on. It stops when a size
gave nothing in its time, or when MINUTES have passed.

A circuit found is an upper bound. A size that gave nothing proves nothing: the file says how long was spent there."""
import json, re, subprocess, sys, time

argv = sys.argv; opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
V, minutes, out = int(argv[1]), float(argv[2]), argv[3]
procs, G, per = int(opt("--procs", "4")), int(opt("--start", "17")), int(opt("--per-size", "1500"))
t0 = time.time(); left = lambda: minutes * 60 - (time.time() - t0)


def value(gates, o, x):
    w = [(x >> i) & 1 for i in range(6)]
    for t, a, b in gates: w.append((t >> (2 * w[a] + w[b])) & 1)
    return w[o]


def right(gates, o):
    return all(0 <= a < 6 + i and 0 <= b < 6 + i and 0 <= t < 16 for i, (t, a, b) in enumerate(gates)) and 0 <= o < 6 + len(gates) and \
        all(value(gates, o, x) == (V >> bin(x).count("1")) & 1 for x in range(64))


best = None; tried = []; seed = 1
while G >= 1 and left() > 30:
    spent = 0; found = None; slice_s = 120
    while spent < per and left() > 30 and found is None:
        s = int(min(slice_s, per - spent, left() - 10)); spent += s
        if s < 5: break
        ps = [subprocess.Popen(["./evolve_sym", "6", "2", str(V), str(G), str(s), str(seed + i)], stdout=subprocess.PIPE, text=True) for i in range(procs)]; seed += procs
        for p in ps:
            text = p.communicate()[0]; m = re.search(r"FOUND (\d+) gates: (\[.*\]) read at wire (\d+)", text)
            if m:
                gates = [tuple(g) for g in json.loads(m.group(2))]; o = int(m.group(3))
                assert int(m.group(1)) == len(gates) <= G and right(gates, o), "the search printed a circuit that is wrong"
                if found is None or len(gates) < len(found[0]): found = (gates, o)
    if found is None:
        tried.append({"gates": G, "seconds_at_this_size": spent, "processes": procs}); break
    best = {"gates": len(found[0]), "circuit": [list(g) for g in found[0]], "read_at_wire": found[1], "asked_for_at_most": G, "seconds_at_this_size": spent}
    print("found %d gates (asked for at most %d) after %d s at that size" % (len(found[0]), G, spent), flush=True)
    G = len(found[0]) - 1
json.dump({"n": 6, "v": V, "best": best, "nothing_found_at": tried, "seconds": round(time.time() - t0), "processes": procs}, open(out, "w"), indent=1)
print("v=%d: best %s gates; nothing found at %s" % (V, best and best["gates"], [t["gates"] for t in tried]))
