#!/usr/bin/env python3
"""Independent checker for the type-coverage results. Pure Python 3, reads only results.json
(which contains the type chart of each generation). For every question it tries ALL subsets of
attack types, smallest first, and confirms the minimum and the complete list of optimal sets.
It also checks the hand-checkable witnesses and the 'best k types' tables.
Usage: python verify.py [results.json]"""
import json, sys
from itertools import combinations
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results.json", encoding="utf-8"))
def factor(chart, att, typing):
    f = 1.0
    for t in typing: f *= chart[att][t] / 100
    return f
for label, c in R["charts"].items():
    chart, T = c["chart_percent"], c["types"]
    pools = {"single types": [(t,) for t in T],
             "all single and dual typings": [(t,) for t in T] + list(combinations(T, 2)),
             "typings that exist among Pokémon": [tuple(e["types"]) for e in c["existing_typings"]]}
    for q, v in c["questions"].items():
        pool_name, kind = q.split(" | "); need = 2.0 if kind == "super-effective" else 1.0
        hitters = [{a for a in T if factor(chart, a, ty) >= need} for ty in pools[pool_name]]
        impossible = [list(ty) for ty, h in zip(pools[pool_name], hitters) if not h]
        assert impossible == v["cannot_be_hit"], (label, q)
        if impossible:
            assert v["minimum"] is None; print(f"OK {label:7s} {q}: impossible, nothing is strong against {impossible}"); continue
        found = None
        for k in range(1, len(T) + 1):
            sols = [list(s) for s in combinations(T, k) if all(h & set(s) for h in hitters)]
            if sols: found = (k, sols); break
        assert found[0] == v["minimum"] and len(found[1]) == v["n_optimal_sets"], (label, q, found[0], len(found[1]))
        assert v["optimal_sets"] == found[1][:400]
        note = ""
        if "disjoint_witness" in v:
            seen = set()
            for w in v["disjoint_witness"]:
                h = {a for a in T if factor(chart, a, w["typing"]) >= 2}
                assert h == set(w["hit_by"]) and not (h & seen); seen |= h
            if v["witness_proves_minimum"]: assert len(v["disjoint_witness"]) == v["minimum"]; note = " (also shown by a hand-checkable witness)"
        print(f"OK {label:7s} {q}: minimum {found[0]}, {len(found[1])} optimal sets, all smaller sets fail{note}")
    for pool_name, tab in c["best_k"].items():
        if pool_name.startswith("Pokémon"):
            pool = [tuple(e["types"]) for e in c["existing_typings"]]; w = [e["pokemon"] for e in c["existing_typings"]]
        else:
            pool = pools[pool_name]; w = [1] * len(pool)
        hitters = [{a for a in T if factor(chart, a, ty) >= 2} for ty in pool]
        for k, e in tab.items():
            best = max(sum(x for h, x in zip(hitters, w) if h & set(s)) for s in combinations(T, int(k)))
            assert best == e["hit"] and sum(w) == e["of"]
    print(f"OK {label:7s} best sets of 1 to 6 attack types confirmed")
print("ALL CHECKS PASSED")
