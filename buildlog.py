#!/usr/bin/env python3
"""buildlog.py BUILD_LOG ORDER_JSON: reads what `lake build` printed and says how far it came: how many of the
library's modules were built, how much module time that was, which were slowest, and which families of modules took
the time. A module's time is the one lake prints beside it. The maintainer's own code; it reads two files."""
import collections, json, re, sys

log = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines()
order = json.load(open(sys.argv[2], encoding="utf-8"))
unit = {"ms": 0.001, "s": 1.0, "m": 60.0}
built, jobs = {}, 0
for l in log:
    m = re.search(r"\[(\d+)/(\d+)\] Built (\S+) \(([\d.]+)(ms|s|m)\)", l)
    if m:
        built[m.group(3)] = float(m.group(4)) * unit[m.group(5)]; jobs = max(jobs, int(m.group(2)))
mine = {k: v for k, v in built.items() if k in set(order)}
print("lines in the log: %d | modules lake reports built: %d | of the library's %d modules: %d built, %d not | jobs lake planned: %d"
      % (len(log), len(built), len(order), len(mine), len(order) - len(mine), jobs))
total = sum(mine.values())
print("module time for the built ones: %.0f s in all | mean %.1f s | over 60 s: %d modules, %.0f s together"
      % (total, total / max(1, len(mine)), sum(1 for v in mine.values() if v > 60), sum(v for v in mine.values() if v > 60)))
print("slowest fifteen:", [(round(v), k) for v, k in sorted(((v, k) for k, v in mine.items()))[-15:]])
fold = lambda s: re.sub(r"\d+$", "#", s)
fam = collections.defaultdict(lambda: [0, 0, 0.0])
for k in order: fam[fold(k)][0] += 1
for k, v in mine.items(): fam[fold(k)][1] += 1; fam[fold(k)][2] += v
print("families by module time (files in the family, built, seconds):")
for k, (n, b, s) in sorted(fam.items(), key=lambda kv: -kv[1][2])[:30]: print("   %5d %5d %9.0f s  %s" % (n, b, s, k))
left = [(n - b, n, k) for k, (n, b, s) in fam.items() if n > b]
print("families with modules not built: %d | the largest:" % len(left), [(a, n, k) for a, n, k in sorted(left)[-15:]])
done = "Build completed successfully" in "\n".join(log[-40:])
print("lake said the build completed:", done)
