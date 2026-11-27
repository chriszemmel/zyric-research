#!/usr/bin/env python3
"""Independent checker for the tile-map results. Pure Python 3, no packages, shares no code
with the search (bnb.cpp / driver.py).

 A. Re-scores every published layout (ours and the geofacet baseline) from the geography file.
 B. Re-proves optimality: an own exhaustive search shows that NO connected layout on the same
    canvas with at most the same number of flips has a smaller neighbour error.
 C. Sanity check of that search against plain brute force (no pruning at all) on a 6-state
    sub-map, where all 60,480 layouts can simply be listed.
 D. Re-scores and re-proves the stricter north-south variants.
Usage: python verify.py [results.json] [--full]   (--full also re-proves the entries with flips > 0)"""
import json, sys, time, itertools

MARGIN_KM = 50.0

def contact(p, q):
    dr = abs(p[0] - q[0]); dc = abs(p[1] - q[1])
    return 2 if dr + dc == 1 else (1 if dr == 1 and dc == 1 else 0)

def score(layout, geo):
    """layout: code -> [row, col]. Returns (error in half points, flips, ties, connected)."""
    codes = sorted(geo["units"]); nb = {frozenset(e) for e in geo["adjacent"]}
    assert sorted(layout) == codes and len({tuple(v) for v in layout.values()}) == len(codes)
    err = flips = ties = 0
    for a, b in itertools.combinations(codes, 2):
        s = contact(layout[a], layout[b])
        err += (2 - s) if frozenset((a, b)) in nb else s
        north = geo["units"][a]["y_km"] - geo["units"][b]["y_km"]
        east = geo["units"][a]["x_km"] - geo["units"][b]["x_km"]
        down = layout[a][0] - layout[b][0]; right = layout[a][1] - layout[b][1]
        if abs(north) > MARGIN_KM:
            if (north > 0) == (down > 0) and down != 0: flips += 1
            elif down == 0: ties += 1
        if abs(east) > MARGIN_KM:
            if (east > 0) == (right < 0) and right != 0: flips += 1
            elif right == 0: ties += 1
    cells = {tuple(v) for v in layout.values()}; todo = [next(iter(cells))]; seen = set(todo)
    while todo:
        r, c = todo.pop()
        for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if q in cells and q not in seen: seen.add(q); todo.append(q)
    return err, flips, ties, len(seen) == len(cells)

def exists_better(geo, R, C, max_flips, max_err, codes=None, prune=True, strict_km=None):
    """Exhaustive: is there a connected layout on an R x C canvas with flips <= max_flips and
    error <= max_err (half points)? Returns such a layout or None, plus the number of nodes visited."""
    codes = codes or sorted(geo["units"]); n = len(codes)
    nb = {frozenset(e) for e in geo["adjacent"]}
    cells = [(r, c) for r in range(R) for c in range(C)]
    U = geo["units"]
    isnb = [[frozenset((a, b)) in nb for b in codes] for a in codes]
    def sg(d): return 1 if d > MARGIN_KM else (-1 if d < -MARGIN_KM else 0)
    NS = [[sg(U[a]["y_km"] - U[b]["y_km"]) for b in codes] for a in codes]
    EW = [[sg(U[a]["x_km"] - U[b]["x_km"]) for b in codes] for a in codes]
    def sg2(d): return 0 if strict_km is None else (1 if d > strict_km else (-1 if d < -strict_km else 0))
    SNS = [[sg2(U[a]["y_km"] - U[b]["y_km"]) for b in codes] for a in codes]
    def pair(i, j, p, q):            # (error, flips) of state i on p and state j on q
        s = contact(p, q); e = (2 - s) if isnb[i][j] else s
        f = 0; down = p[0] - q[0]; right = p[1] - q[1]
        if NS[i][j] and NS[i][j] * down > 0: f += 1
        if EW[i][j] and EW[i][j] * right < 0: f += 1
        if SNS[i][j] and SNS[i][j] * down >= 0: f += 10 ** 6      # strict variant: clearly further north => strictly higher row
        return e, f
    # place states from north to south (a different order than the C++ search uses)
    order = sorted(range(n), key=lambda i: -U[codes[i]]["y_km"])
    pos = {}; used = set(); nodes = 0; found = None
    def is_connected():
        cs = set(pos.values()); todo = [next(iter(cs))]; seen = set(todo)
        while todo:
            r, c = todo.pop()
            for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if q in cs and q not in seen: seen.add(q); todo.append(q)
        return len(seen) == len(cs)
    def go(k, err, fl):
        nonlocal nodes, found
        nodes += 1
        if found is not None: return
        if k == n:
            if is_connected(): found = {codes[i]: list(pos[i]) for i in pos}
            return
        if prune:
            # every unplaced state must still sit somewhere: add its cheapest possible cost
            lb = err
            for j in order[k:]:
                best = None
                for q in cells:
                    if q in used: continue
                    e = f = 0
                    for i in pos:
                        de, df = pair(j, i, q, pos[i]); e += de; f += df
                        if fl + f > max_flips: break
                    else:
                        if best is None or e < best: best = e
                if best is None: return
                lb += best
                if lb > max_err: return
        i = order[k]
        for q in cells:
            if q in used: continue
            e = f = 0
            for j in pos:
                de, df = pair(i, j, q, pos[j]); e += de; f += df
            if err + e > max_err or fl + f > max_flips: continue
            pos[i] = q; used.add(q)
            go(k + 1, err + e, fl + f)
            del pos[i]; used.discard(q)
    go(0, 0, 0)
    return found, nodes

def brute_force_min(geo, R, C, max_flips, codes):
    best = None
    cells = [(r, c) for r in range(R) for c in range(C)]
    sub = {"units": {k: geo["units"][k] for k in codes},
           "adjacent": [e for e in geo["adjacent"] if e[0] in codes and e[1] in codes]}
    for perm in itertools.permutations(cells, len(codes)):
        lay = dict(zip(codes, perm))
        err, fl, _, conn = score(lay, sub)
        if conn and fl <= max_flips and (best is None or err < best): best = err
    return best, sub

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    res = json.load(open(args[0] if args else "results.json", encoding="utf-8"))
    geo = res["geography"]; full = "--full" in sys.argv
    print("C. search vs. plain brute force on a 6-state sub-map (3 x 3 canvas)")
    codes6 = res["selftest"]["codes"]
    bf, sub = brute_force_min(geo, 3, 3, 0, codes6)
    assert bf == res["selftest"]["min_error_half_points"], (bf, res["selftest"])
    hit, _ = exists_better(sub, 3, 3, 0, bf, codes6); miss, _ = exists_better(sub, 3, 3, 0, bf - 1, codes6)
    assert hit is not None and miss is None
    print(f"  OK brute force over all layouts: minimum error {bf/2}; the pruned search agrees")
    print("A. re-scoring published layouts")
    for name, b in res["baselines"].items():
        err, fl, ti, conn = score(b["grid"], geo)
        assert (err, fl) == (b["error_half_points"], b["flips"]), name
        print(f"  OK baseline {name}: error {err/2}, flips {fl}, ties {ti}")
    for e in res["layouts"]:
        err, fl, ti, conn = score(e["grid"], geo)
        R, C = e["canvas"]
        assert conn and (err, fl, ti) == (e["error_half_points"], e["flips"], e["ties"])
        assert all(0 <= v[0] < R and 0 <= v[1] < C for v in e["grid"].values())
        print(f"  OK {R}x{C} layout: error {err/2}, flips {fl}, ties {ti}, connected")
    print("B. optimality proofs (exhaustive)")
    for e in res["layouts"]:
        R, C = e["canvas"]
        if e["flips"] > 0 and not full:
            print(f"  [skipped without --full] {R}x{C}, flips <= {e['flips']}"); continue
        t0 = time.time()
        better, nodes = exists_better(geo, R, C, e["flips"], e["error_half_points"] - 1)
        assert better is None, ("better layout exists!", better)
        print(f"  OK {R}x{C}, flips <= {e['flips']}: no connected layout with error below {e['error_half_points']/2} "
              f"({nodes} search nodes, {time.time()-t0:.0f}s)")
    print("D. stricter north-south variant (a state more than X km further north must sit in a higher row)")
    for e in res.get("strict_variants", []):
        R, C = e["canvas"]; X = e["threshold_km"]; t0 = time.time()
        if e.get("grid") is None:
            # impossibility by counting: a chain of states, each more than X km north of the next,
            # needs one row per state
            ys = sorted(((geo["units"][c]["y_km"], c) for c in geo["units"]), reverse=True)
            best = {}
            for y, c in ys:
                best[c] = 1 + max([best[d] for yd, d in ys if yd - y > X and d in best], default=0)
            longest = max(best.values())
            assert longest > R
            print(f"  OK {R}x{C}, X = {X} km: impossible, {longest} states lie pairwise more than {X} km apart north-south and would need {longest} rows"); continue
        err, fl, ti, conn = score(e["grid"], geo)
        assert conn and fl == 0 and err == e["error_half_points"]
        U = geo["units"]
        for a in e["grid"]:
            for b in e["grid"]:
                if U[a]["y_km"] - U[b]["y_km"] > X: assert e["grid"][a][0] < e["grid"][b][0], (a, b)
        better, nodes = exists_better(geo, R, C, 0, err - 1, strict_km=X)
        assert better is None
        print(f"  OK {R}x{C}, X = {X} km: error {err/2}, rule satisfied, nothing better exists ({nodes} search nodes, {time.time()-t0:.0f}s)")
    print("ALL CHECKS PASSED")
