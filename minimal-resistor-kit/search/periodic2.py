"""Exhaustive search for decade-repeating kits on a FINITE range.
Kit = chosen E24 mantissas x kit decades. Targets = target series x target decades."""
import itertools, sys, json, time
from fractions import Fraction
from common import E24
from engine import networks, hits
E96 = [round(10 ** (2 + i / 96)) for i in range(96)]

def build_terms(targets, kit_decades, tol, k, mode):
    """target -> minimal mantissa bitmasks."""
    idx = {m: i for i, m in enumerate(E24)}
    vals = sorted(m * 10 ** d for m in E24 for d in kit_decades)
    mant = {}
    for m in E24:
        for d in kit_decades: mant[m * 10 ** d] = idx[m]
    ts = sorted(targets)
    cover = {t: set() for t in ts}
    for num, den, mem, _ in networks(vals, k, mode):
        hs = hits(num, den, ts, tol)
        if hs:
            mask = 0
            for v in mem: mask |= 1 << mant[v]
            for t in hs: cover[t].add(mask)
    out = {}
    for t, masks in cover.items():
        keep = []
        for s in sorted(masks, key=lambda x: x.bit_count()):
            if not any(q & s == q for q in keep): keep.append(s)
        out[t] = keep
    return out

def smallest(terms, max_size=24):
    tl = sorted(terms.values(), key=len)
    if any(len(t) == 0 for t in tl): return None, []
    for size in range(1, max_size + 1):
        sols = []
        for comb in itertools.combinations(range(24), size):
            mask = 0
            for i in comb: mask |= 1 << i
            for ts in tl:
                for q in ts:
                    if q & mask == q: break
                else: break
            else:
                sols.append(mask)
        if sols: return size, sols
    return None, []

if __name__ == "__main__":
    k = int(sys.argv[1]); mode = sys.argv[2]; tser = sys.argv[3]
    kit_dec = range(int(sys.argv[4]), int(sys.argv[5]) + 1)   # decades of kit, 0 = 1.0-9.1 ohm
    tols = sys.argv[6:]
    if tser == "E24": targets = [m * 10 ** d for m in E24 for d in range(7)]
    else: targets = [m * 10 ** d for m in E96 for d in range(6)] if False else [m * 10 ** (d - 1) for m in E96 for d in range(1, 8)]
    for tol in tols:
        t0 = time.time()
        terms = build_terms(targets, kit_dec, Fraction(tol), k, mode)
        unc = [t for t, v in terms.items() if not v]
        size, sols = smallest(terms)
        show = [[E24[i] for i in range(24) if s >> i & 1] for s in sols[:5]]
        print(f"k={k} mode={mode} targets={tser} kitdec={kit_dec.start}..{kit_dec.stop-1} tol={tol}: min={size} #sets={len(sols)} unc={len(unc)} {show} [{time.time()-t0:.0f}s]", flush=True)
