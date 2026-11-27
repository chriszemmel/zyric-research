#!/usr/bin/env python3
"""Independent check of the sensitivity table: for each setting, is the claimed best zero-flip
5 x 5 error really the minimum? Two exhaustive searches per setting: one must find a layout at
the claimed value, one must prove that nothing below it exists.

Generalises exists_better() from verify.py to other weights and flip thresholds. Weights are in
half points: (true neighbour drawn by corner only, true neighbour apart, false edge, false corner).

Usage: python sens_check.py [setting-index ...]
"""
import json, sys, time

import verify

SETTINGS = [
    # name, weights (nb_corner, nb_apart, non_edge, non_corner) in half points, flip margin km, claimed best (points)
    ("as defined", (1, 2, 2, 1), 50, 13.5),
    ("corner contact counts as nothing", (2, 2, 2, 0), 50, 12),
    ("corner contact counts in full", (0, 2, 2, 2), 50, 9),
    ("lost borders weigh double", (2, 4, 2, 1), 50, 21),
    ("false contacts weigh double", (1, 2, 4, 2), 50, 17),
    ("only real borders count", (1, 2, 0, 0), 50, 6),
    ("flip threshold 25 km", (1, 2, 2, 1), 25, 14),
    ("flip threshold 75 km", (1, 2, 2, 1), 75, 12.5),
    ("flip threshold 100 km", (1, 2, 2, 1), 100, 11.5),
]


def search(geo, R, C, w, margin, max_err):
    """Is there a connected R x C layout with zero flips (at this margin) and error <= max_err (half points)?"""
    nb_corner, nb_apart, non_edge, non_corner = w
    codes = sorted(geo["units"]); n = len(codes)
    nb = {frozenset(e) for e in geo["adjacent"]}
    U = geo["units"]
    cells = [(r, c) for r in range(R) for c in range(C)]
    isnb = [[frozenset((a, b)) in nb for b in codes] for a in codes]
    def sg(d): return 1 if d > margin else (-1 if d < -margin else 0)
    NS = [[sg(U[a]["y_km"] - U[b]["y_km"]) for b in codes] for a in codes]
    EW = [[sg(U[a]["x_km"] - U[b]["x_km"]) for b in codes] for a in codes]
    def pair(i, j, p, q):
        s = verify.contact(p, q)
        if isnb[i][j]: e = 0 if s == 2 else (nb_corner if s == 1 else nb_apart)
        else: e = non_edge if s == 2 else (non_corner if s == 1 else 0)
        down = p[0] - q[0]; right = p[1] - q[1]
        bad = (NS[i][j] and NS[i][j] * down > 0) or (EW[i][j] and EW[i][j] * right < 0)
        return e, bad
    order = sorted(range(n), key=lambda i: -U[codes[i]]["y_km"])
    pos = {}; used = set(); found = None; nodes = 0
    def connected():
        cs = set(pos.values()); todo = [next(iter(cs))]; seen = set(todo)
        while todo:
            r, c = todo.pop()
            for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if q in cs and q not in seen: seen.add(q); todo.append(q)
        return len(seen) == len(cs)
    def go(k, err):
        nonlocal found, nodes
        nodes += 1
        if found is not None: return
        if k == n:
            if connected(): found = {codes[i]: list(pos[i]) for i in pos}
            return
        lb = err
        for j in order[k:]:
            best = None
            for q in cells:
                if q in used: continue
                e = 0; ok = True
                for i in pos:
                    de, bad = pair(j, i, q, pos[i])
                    if bad: ok = False; break
                    e += de
                if ok and (best is None or e < best): best = e
            if best is None: return
            lb += best
            if lb > max_err: return
        i = order[k]
        for q in cells:
            if q in used: continue
            e = 0; ok = True
            for j in pos:
                de, bad = pair(i, j, q, pos[j])
                if bad: ok = False; break
                e += de
            if not ok or err + e > max_err: continue
            pos[i] = q; used.add(q)
            go(k + 1, err + e)
            del pos[i]; used.discard(q)
    go(0, 0)
    return found, nodes


def main():
    R = json.load(open("results.json", encoding="utf-8")); geo = R["geography"]
    pick = [int(a) for a in sys.argv[1:]] or range(len(SETTINGS))
    out = []
    for k in pick:
        name, w, margin, claim = SETTINGS[k]
        target = int(round(claim * 2))
        t0 = time.time()
        hit, n1 = search(geo, 5, 5, w, margin, target)
        miss, n2 = search(geo, 5, 5, w, margin, target - 1)
        ok = hit is not None and miss is None
        row = {"setting": name, "claimed_best": claim, "found_at_claim": hit is not None,
               "nothing_below_claim": miss is None, "confirmed": ok, "nodes": n1 + n2,
               "seconds": round(time.time() - t0)}
        print(json.dumps(row), flush=True)
        out.append(row)


if __name__ == "__main__":
    main()
