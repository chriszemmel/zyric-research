"""Exhaustive check on a small instance, written independently of the search: every journey is
considered (no dominance, no bounds). E(station, t, mask) = earliest time all targets can be reached
when standing at `station` from time t having visited `mask`; computed by full recursion over every
departing train and every possible alighting stop (memoised, so the same sub-question is not
recomputed, but nothing is skipped). The best tour is min over every possible first train of E - start.
Rule: alight (the start station and every regular alighting stop count). Usage:
python brute.py instance.txt states(comma) transfer_s
"""
import sys
from functools import lru_cache
sys.setrecursionlimit(100000)
src, states, T = sys.argv[1], list(map(int, sys.argv[2].split(","))), int(sys.argv[3])
bitof = {s: 1 << i for i, s in enumerate(states)}; FULL = (1 << len(states)) - 1
st = {}; conns = []
for line in open(src, encoding="utf-8"):
    p = line.split()
    if p[0] == "N": st[int(p[1])] = int(p[2])
    else: conns.append(tuple(int(x) for x in p[1:]))
conns.sort()
by_trip = {}
for c in conns: by_trip.setdefault(c[4], []).append(c)
for v in by_trip.values(): v.sort()
deps = {}
for c in conns:
    if c[5]: deps.setdefault(c[2], []).append(c)
INF = 10 ** 9

def ride(c):
    """All (arrival time, station, regular stop) where one may alight after boarding connection c."""
    seq = by_trip[c[4]]; i = seq.index(c); out = []
    for d in seq[i:]:
        if d[6]: out.append((d[1], d[3], d[8]))
    return out

ACTIVE = set()   # with a zero transfer time, zero-length trains can lead in a circle at one instant; a circle never helps

@lru_cache(maxsize=None)
def E(station, t, mask):
    if mask == FULL: return t - T              # arrived at time t - T
    if (station, t, mask) in ACTIVE: return INF
    ACTIVE.add((station, t, mask))
    best = INF
    for c in deps.get(station, []):
        if c[0] < t: continue
        for arr, v, reg in ride(c):
            m = mask | (bitof[st[v]] if reg else 0)
            if m == FULL: best = min(best, arr); continue
            best = min(best, E(v, arr + T, m))
    ACTIVE.discard((station, t, mask))
    return best

best = INF; arg = None
for c in conns:
    if not c[5]: continue
    m0 = bitof[st[c[2]]]
    for arr, v, reg in ride(c):
        m = m0 | (bitof[st[v]] if reg else 0)
        e = arr if m == FULL else E(v, arr + T, m)
        if e < INF and e - c[0] < best: best = e - c[0]; arg = c
print({"best_s": best if best < INF else -1, "first_dep": arg[0] if arg else None})
