#!/usr/bin/env python3
"""Independent checker for the minimal resistor kit results. Pure Python 3, no packages.
It does not import any search code. It reads results.json and re-derives everything:

 A. every published recipe: the network really is built from kit values and really lands
    within the stated tolerance of its target (exact rational arithmetic); the worst deviation
    of each kit is recomputed; exact kits (tolerance 0) and approximate kits are labelled;
 A2. the two kits built under the rules of the 2011 result reach exactly the stated targets;
 B. minimality of the repeating kits: for every (max parts, topology, tolerance) it enumerates
    EVERY set of one mantissa fewer and confirms that none of them works;
 C. a naive cross-check on a small case (E6 only), where kits are simulated directly
    without the 'which mantissas does a network need' shortcut.
Usage: python verify.py [results.json] [--quick]   (--quick skips the three-resistor minimality proofs)"""
import json, sys, itertools, time
from fractions import Fraction as Fr
from bisect import bisect_left

E24 = [10,11,12,13,15,16,18,20,22,24,27,30,33,36,39,43,47,51,56,62,68,75,82,91]
SPAN = 4

def evaluate(formula, vals):
    """Evaluate a recipe such as '({0}+{1})||{2}' on integer values, exactly."""
    expr = formula.format(*[f"V({v})" for v in vals]).replace("||", "|")
    class V:
        def __init__(s, x): s.x = Fr(x)
        def __add__(s, o): return V(s.x + o.x)                       # series
        def __or__(s, o): return V(s.x * o.x / (s.x + o.x))          # parallel
    return eval(expr, {"V": V, "__builtins__": {}}).x                # only + | ( ) and V(int)

def safe_formula(formula):
    return set(formula) <= set("{}0123+|() ") and len(formula) < 40

def all_networks(vals, k, mode):
    """Every network of <= k resistors: yields (numerator, denominator, tuple_of_values)."""
    for a in vals: yield a, 1, (a,)
    if k >= 2:
        for i, a in enumerate(vals):
            for b in vals[i:]:
                if "s" in mode: yield a + b, 1, (a, b)
                if "p" in mode: yield a * b, a + b, (a, b)
    if k >= 3:
        for i, a in enumerate(vals):
            for j in range(i, len(vals)):
                b = vals[j]
                for c in vals[j:]:
                    if "s" in mode: yield a + b + c, 1, (a, b, c)
                    if "p" in mode: yield a * b * c, a * b + a * c + b * c, (a, b, c)
                    if "s" in mode and "p" in mode:
                        for x, y, z in ((a, b, c), (a, c, b), (b, c, a)):
                            yield (x + y) * z, x + y + z, (x, y, z)          # (x+y)||z
                            yield x * y + z * (x + y), x + y, (x, y, z)      # (x||y)+z

def within(num, den, T, p, q):
    """|num/den - T| <= (p/q) * T, integers only."""
    return q * abs(num - T * den) <= p * T * den

def requirement_table(k, mode, tols):
    """For each tolerance: target mantissa -> set of bitmasks (mantissas a working network needs)."""
    vals = sorted(m * 10 ** d for m in E24 for d in range(2 * SPAN + 1))
    bit = {m * 10 ** d: i for i, m in enumerate(E24) for d in range(2 * SPAN + 1)}
    targets = [m * 10 ** SPAN for m in E24]
    loosest = max(tols)
    need = {t: {T: set() for T in targets} for t in tols}
    lo_f = [T * (1 - float(loosest)) * (1 - 1e-9) for T in targets]
    for num, den, mem in all_networks(vals, k, mode):
        v = num / den
        if v < lo_f[0] or v > targets[-1] * 1.06: continue
        i = max(0, bisect_left(targets, v) - 1)
        for T in targets[i:i + 2]:
            for t in tols:
                if within(num, den, T, t.numerator, t.denominator):
                    m = 0
                    for x in mem: m |= 1 << bit[x]
                    need[t][T].add(m)
    return need

def works(mask, need_t):
    for T, masks in need_t.items():
        if not any(m & mask == m for m in masks): return False
    return True

def check_repeating(R, quick):
    groups = {}
    for e in R["repeating"]: groups.setdefault((e["max_parts"], e["mode"]), []).append(e)
    for (k, mode), entries in sorted(groups.items()):
        if quick and k == 3 and mode == "sp":
            print(f"  [skipped in --quick mode] {k} parts, {mode}"); continue
        t0 = time.time()
        tols = [Fr(e["tolerance"]) for e in entries]
        need = requirement_table(k, mode, tols)
        for e in entries:
            tol = Fr(e["tolerance"]); m = e["min_mantissas"]; nt = need[tol]
            # A: recipes
            kit = set(e["recommended"]); assert len(kit) == m and kit <= set(E24)
            assert len(e["witness"]) == 24
            for tgt, w in e["witness"].items():
                T = int(tgt) * 10 ** (SPAN - 2); vals = w["values"]
                assert safe_formula(w["formula"]) and len(vals) <= k
                for v in vals:
                    mant = v
                    while mant % 10 == 0 and mant > 91: mant //= 10
                    assert mant in kit, (tgt, v)
                    assert 10 ** 0 * 10 <= v <= 91 * 10 ** (2 * SPAN)
                x = evaluate(w["formula"], vals)
                assert abs(x - T) <= tol * T, (tgt, w)
                if mode == "p": assert "+" not in w["formula"]
                if mode == "s": assert "|" not in w["formula"]
            # every listed optimal set works
            for s in e["optimal_sets"]:
                mask = sum(1 << E24.index(x) for x in s); assert len(s) == m and works(mask, nt)
            # B: no set with one mantissa fewer works (then no smaller set works either: adding
            #    values to a working kit keeps it working)
            n_checked = 0
            for comb in itertools.combinations(range(24), m - 1):
                mask = 0
                for i in comb: mask |= 1 << i
                n_checked += 1
                assert not works(mask, nt), ("smaller kit found!", comb)
            # and the number of optimal sets is complete
            n_opt = sum(1 for comb in itertools.combinations(range(24), m) if works(sum(1 << i for i in comb), nt))
            assert n_opt == e["n_optimal_sets"] == len(e["optimal_sets"])
            print(f"  OK {k} parts, {mode:2s}, tol {e['tolerance']:>6}: {m} values per decade work "
                  f"({n_opt} such sets); all {n_checked} sets of {m-1} fail")
        print(f"     [{time.time()-t0:.0f}s]", flush=True)

def check_finite(R):
    for e in R["finite_kits"]:
        tol = Fr(e["tolerance"]); kit = set(e["kit"]); k = e["max_parts"]; worst = Fr(0)
        targets = [m * 10 ** d for d in range(7) for m in E24]
        assert kit <= set(targets) and len(kit) == e["size"] and len(e["witness"]) == 168
        for T in targets:
            w = e["witness"][str(T)]
            assert safe_formula(w["formula"]) and len(w["values"]) <= k and set(w["values"]) <= kit
            if e["mode"] == "p": assert "+" not in w["formula"]
            x = evaluate(w["formula"], w["values"])
            assert abs(x - T) <= tol * T, (T, w)
            worst = max(worst, abs(x - T) / T) if T != targets[0] else abs(x - T) / T
        assert abs(float(worst) - e["worst_error"]) < 1e-12
        kind = "EXACT" if tol == 0 else "approximate"
        print(f"  OK finite kit '{e['name']}' [{kind}]: {e['size']} values build all 168 standard values "
              f"(1.0 ohm - 9.1 Mohm), <= {k} parts, allowed {float(tol):.2%}, worst deviation {float(worst):.4%}  [{e['status']}]")

def check_comparison(R):
    """2011 rules: parallel only, <= 3 parts, 4 %. Recount what the two comparison kits reach."""
    c = R["comparison_2011"]; targets = [m * 10 ** d for d in range(7) for m in E24]
    for key in ("ours_same_rules_19_values", "ours_same_rules_159_of_168"):
        kit = sorted(c[key]["kit"]); reached = set()
        for num, den, mem in all_networks(kit, 3, "p"):
            v = num / den; i = max(0, bisect_left(targets_sorted, v) - 1)
            for T in targets_sorted[i:i + 2]:
                if within(num, den, T, 4, 100): reached.add(T)
        missing = sorted(set(targets) - reached)
        assert missing == sorted(c[key]["uncovered"]) and len(kit) == c[key]["values"]
        print(f"  OK 2011 rules (parallel only, <= 3 parts, 4 %): our {len(kit)}-value kit reaches {len(reached)} of 168 "
              f"(published figure: 19 values, 159 of 168)")
targets_sorted = sorted(m * 10 ** d for d in range(7) for m in E24)

def check_in_range(R):
    """Repeating kits confined to the 7 decades 1 ohm .. 9.1 Mohm (two parts, series/parallel)."""
    vals = sorted(m * 10 ** d for m in E24 for d in range(7)); bit = {m * 10 ** d: i for i, m in enumerate(E24) for d in range(7)}
    for e in R["repeating_in_range"]:
        tol = Fr(e["tolerance"]); m = e["min_mantissas"]
        need = {T: set() for T in vals}
        for num, den, mem in all_networks(vals, 2, "sp"):
            v = num / den; i = max(0, bisect_left(vals, v) - 1)
            for T in vals[i:i + 2]:
                if within(num, den, T, tol.numerator, tol.denominator):
                    need[T].add(sum({1 << bit[x] for x in mem}))
        for s in e["optimal_sets"]: assert works(sum(1 << E24.index(x) for x in s), need)
        assert not any(works(sum(1 << i for i in c), need) for c in itertools.combinations(range(24), m - 1))
        n_opt = sum(1 for c in itertools.combinations(range(24), m) if works(sum(1 << i for i in c), need))
        assert n_opt == e["n_optimal_sets"]
        print(f"  OK in-range repeating kit, tol {e['tolerance']:>6}: {m} per decade ({7*m} values) is the minimum; {n_opt} such sets")

def naive_crosscheck():
    """E6 targets from E6 mantissas, two parts, 5 %: simulate each of the 63 kits directly."""
    E6 = [10, 15, 22, 33, 47, 68]; tol = Fr(5, 100)
    def ok_direct(sub):
        kit = sorted(m * 10 ** d for m in sub for d in range(9))
        reach = [Fr(a) for a in kit]
        for i, a in enumerate(kit):
            for b in kit[i:]: reach += [Fr(a + b), Fr(a * b, a + b)]
        return all(any(abs(x - T) <= tol * T for x in reach) for T in (m * 10 ** 4 for m in E6))
    direct = {s for r in range(1, 7) for s in itertools.combinations(E6, r) if ok_direct(s)}
    # shortcut method (which mantissas does a network need?), written again for E6
    vals = sorted(m * 10 ** d for m in E6 for d in range(9)); need = {m * 10 ** 4: set() for m in E6}
    def norm(x):
        while x > 99: x //= 10
        return x
    need = {T: set() for T in need}
    for num, den, mem in all_networks(vals, 2, "sp"):
        for T in need:
            if within(num, den, T, 5, 100): need[T].add(frozenset(norm(x) for x in mem))
    short = {s for r in range(1, 7) for s in itertools.combinations(E6, r)
             if all(any(req <= set(s) for req in need[T]) for T in need)}
    assert direct == short, "shortcut method disagrees with direct simulation"
    smallest = min(len(s) for s in direct)
    print(f"  OK naive cross-check (E6 from E6, 5 %): both methods agree on all 63 kits; smallest working kit has {smallest} mantissas")

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    R = json.load(open(args[0] if args else "results.json"))
    quick = "--quick" in sys.argv
    print("C. naive cross-check"); naive_crosscheck()
    print("A. finite kits (recipes for all 168 standard values)"); check_finite(R)
    print("A2. comparison under the 2011 rules"); check_comparison(R)
    print("B. repeating kits: recipes, and exhaustive proof that one value fewer never works"); check_repeating(R, quick)
    print("B2. repeating kits confined to 1 ohm .. 9.1 Mohm"); check_in_range(R)
    print("ALL CHECKS PASSED")
