"""Produce results.json for the minimal resistor kit experiment (search side).
Repeating kits: a set M of E24 mantissas, present in every decade. A target is realised by a
network of at most k kit resistors whose values lie within 4 decades of the target's decade."""
import json, sys, time, itertools
from fractions import Fraction
from common import E24, values, fmt
from engine import networks, hits
from periodic2 import smallest

SPAN = 4
def nets_for_decade(k, mode, max_tol):
    """All networks (within max_tol of some target mantissa in the central decade) from the grid
    of all 24 mantissas x decades -SPAN..+SPAN. Returns list of (target, dev Fraction, mask, tree, nparts)."""
    idx = {m: i for i, m in enumerate(E24)}
    vals = sorted(m * 10 ** d for m in E24 for d in range(0, 2 * SPAN + 1))
    mant = {m * 10 ** d: idx[m] for m in E24 for d in range(0, 2 * SPAN + 1)}
    targets = sorted(m * 10 ** SPAN for m in E24)
    out = []
    for num, den, mem, form in networks(vals, k, mode):
        for t in hits(num, den, targets, max_tol):
            dev = abs(Fraction(num, den) - t) / t
            mask = 0
            for v in mem: mask |= 1 << mant[v]
            out.append((t, dev, mask, (form, mem), len(mem)))
    return out

def terms_at(nets, tol):
    cover = {}
    for t, dev, mask, tree, npar in nets:
        if dev <= tol: cover.setdefault(t, set()).add(mask)
    out = {}
    for t, masks in cover.items():
        keep = []
        for s in sorted(masks, key=lambda x: x.bit_count()):
            if not any(q & s == q for q in keep): keep.append(s)
        out[t] = keep
    return out

def witness(nets, tol, mask):
    """Best network per target for mantissa set `mask`: fewest parts, then smallest deviation."""
    best = {}
    for t, dev, m, tree, npar in nets:
        if dev <= tol and m & mask == m:
            key = (npar, dev)
            if t not in best or key < best[t][0]: best[t] = (key, tree)
    return best

def tree_json(tree):
    form, mem = tree
    return {"formula": form, "values": list(mem)}

if __name__ == "__main__":
    res = {"units": "all resistances are integers in units of 0.1 ohm in finite kits; "
                    "in repeating kits the target decade is 10^4 units (1k..9.1k) and helpers span 4 decades either side",
           "e24": E24, "span_decades": SPAN, "repeating": []}
    TOLS = ["0", "1/200", "1/100", "2/100", "3/100", "4/100", "5/100"]
    for k, mode in ((2, "sp"), (3, "sp"), (2, "p"), (2, "s"), (3, "p")):
        t0 = time.time()
        nets = nets_for_decade(k, mode, Fraction(5, 100))
        print(k, mode, "networks kept:", len(nets), f"{time.time()-t0:.0f}s", flush=True)
        for tol in TOLS:
            T = Fraction(tol)
            terms = terms_at(nets, T)
            assert len(terms) == 24
            size, sols = smallest(terms)
            # rank optimal sets: fewest targets needing k parts, then worst deviation, then mean deviation
            ranked = []
            for s in sols:
                w = witness(nets, T, s)
                nk = sum(1 for t in w if w[t][0][0] == k)
                worst = max(w[t][0][1] for t in w); mean = sum(w[t][0][1] for t in w) / 24
                ranked.append((nk, worst, mean, s, w))
            ranked.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
            nk, worst, mean, s, w = ranked[0]
            entry = {"max_parts": k, "topologies": {"sp": "series and parallel", "p": "parallel only", "s": "series only"}[mode],
                     "mode": mode, "tolerance": tol, "min_mantissas": size, "n_optimal_sets": len(sols),
                     "optimal_sets": [[E24[i] for i in range(24) if q >> i & 1] for q in sols],
                     "recommended": [E24[i] for i in range(24) if s >> i & 1],
                     "recommended_worst_error": float(worst), "recommended_mean_error": float(mean),
                     "recommended_targets_needing_max_parts": nk,
                     "witness": {str(t // 10 ** (SPAN - 2)): tree_json(w[t][1]) for t in sorted(w)}}
            res["repeating"].append(entry)
            print(f" k={k} {mode} tol={tol}: {size} per decade, {len(sols)} optimal sets, recommended {entry['recommended']} worst {float(worst):.4%}", flush=True)
    json.dump(res, open("results_repeating.json", "w"), indent=1)
