"""Unrestricted kits on the finite range 1.0 ohm .. 9.1 Mohm (168 E24 values).
Minimise the number of distinct kit values so that every target is realised
by a network of at most k kit resistors. CP-SAT with a warm start; reports best found."""
import sys, json, time, itertools
from fractions import Fraction
from ortools.sat.python import cp_model
from common import E24, values, fmt
from engine import networks, hits

def build_cover(cands, targets, tol, k, mode):
    ts = sorted(targets)
    cover = {t: set() for t in ts}
    for num, den, mem, _ in networks(sorted(cands), k, mode):
        hs = hits(num, den, ts, tol)
        if hs:
            s = frozenset(mem)
            for t in hs: cover[t].add(s)
    out = {}
    for t, sets in cover.items():
        keep = []
        for s in sorted(sets, key=len):
            if not any(q <= s for q in keep): keep.append(s)
        out[t] = keep
    return out

def covered(kit, cover):
    kit = set(kit)
    return all(any(s <= kit for s in sets) for sets in cover.values())

def greedy_fix(kit, cover):
    kit = set(kit)
    while True:
        unc = [t for t, sets in cover.items() if not any(s <= kit for s in sets)]
        if not unc: return kit
        # add the single value that fixes the most uncovered targets, else a whole term
        best, gain = None, 0
        cand_vals = set(v for t in unc for s in cover[t] for v in s) - kit
        for v in cand_vals:
            g = sum(1 for t in unc if any(s <= kit | {v} for s in cover[t]))
            if g > gain: best, gain = v, g
        if best is None:
            kit |= min(cover[unc[0]], key=lambda s: len(s - kit))
        else:
            kit.add(best)

def prune(kit, cover):
    kit = set(kit)
    for v in sorted(kit):
        if covered(kit - {v}, cover): kit.discard(v)
    return kit

def solve(cands, cover, time_limit, hint, workers=2, allow_uncovered=0, size_cap=0):
    m = cp_model.CpModel()
    x = {v: m.NewBoolVar(f"x{v}") for v in cands}
    tv = {}; skips = []
    for t, sets in cover.items():
        lits = []
        for s in sets:
            if len(s) == 1: lits.append(x[next(iter(s))])
            else:
                if s not in tv:
                    y = m.NewBoolVar("y")
                    for v in s: m.AddImplication(y, x[v])
                    tv[s] = y
                lits.append(tv[s])
        if allow_uncovered:
            sk = m.NewBoolVar('skip'); skips.append(sk); lits.append(sk)
        m.AddBoolOr(lits)
        # valid cut: every realising network contains a "main" value within [t/2.2, 2.2t]
    if size_cap:
        m.Add(sum(x.values()) <= size_cap); m.Minimize(sum(skips))
    else:
        m.Minimize(sum(x.values()))
        if allow_uncovered: m.Add(sum(skips) <= allow_uncovered)
    for v in cands: m.AddHint(x[v], 1 if v in hint else 0)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = workers
    st = s.Solve(m)
    kit = sorted(v for v in cands if s.Value(x[v]))
    return kit, s.StatusName(st), s.BestObjectiveBound()

if __name__ == "__main__":
    tol, k, mode, tlim = Fraction(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    core = [int(c) for c in sys.argv[5].split(",")]
    targets = values(); cands = values()
    t0 = time.time()
    cover = build_cover(cands, targets, tol, k, mode)
    print("terms", sum(len(v) for v in cover.values()), "build", round(time.time() - t0), flush=True)
    start = [m * 10 ** d for m in core for d in range(7)]
    hint = prune(greedy_fix(start, cover), cover)
    print("warm start size", len(hint), flush=True)
    allow = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    cap = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    if cap:
        hint = set(sorted(hint)[:cap])
    kit, status, bound = solve(cands, cover, tlim, hint, allow_uncovered=allow, size_cap=cap)
    unc = [t for t, sets in cover.items() if not any(s <= set(kit) for s in sets)]
    assert cap or len(unc) <= allow
    res = {"tol": sys.argv[1], "k": k, "mode": mode, "status": status, "size": len(kit), "bound": bound,
           "warm_start": len(hint), "core": core, "uncovered": unc, "kit": kit, "kit_fmt": [fmt(v) for v in kit]}
    print(json.dumps(res), flush=True)
    json.dump(res, open(f"finite_{sys.argv[1].replace('/','_')}_{k}_{mode}_{allow}_{cap}.json", "w"))
