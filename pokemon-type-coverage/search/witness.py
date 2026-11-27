"""Add hand-checkable lower-bound witnesses to results.json: a list of typings such that no
attack type is super-effective against two of them. Then at least that many attack types are needed."""
import json, itertools
R = json.load(open("results.json", encoding="utf-8"))
for label, c in R["charts"].items():
    ch = c["chart_percent"]; types = c["types"]
    def se(ty): return frozenset(a for a in types if all(True for _ in [0]) and (ch[a][ty[0]] / 100) * (ch[a][ty[1]] / 100 if len(ty) > 1 else 1) >= 2)
    pools = {"single types": [(t,) for t in types],
             "all single and dual typings": [(t,) for t in types] + list(itertools.combinations(types, 2)),
             "typings that exist among Pokémon": [tuple(e["types"]) for e in c["existing_typings"]]}
    for qname, pool in pools.items():
        q = c["questions"][qname + " | super-effective"]
        if not q["minimum"]: continue
        sets = [(ty, se(ty)) for ty in pool]; sets.sort(key=lambda x: len(x[1]))
        best = []
        def rec(i, chosen, used):
            global best
            if len(chosen) > len(best): best = list(chosen)
            if len(best) >= q["minimum"] or len(chosen) + (len(sets) - i) <= len(best): return
            for j in range(i, len(sets)):
                ty, s = sets[j]
                if s and not (s & used):
                    rec(j + 1, chosen + [ty], used | s)
                    if len(best) >= q["minimum"]: return
        rec(0, [], frozenset())
        q["disjoint_witness"] = [{"typing": list(ty), "hit_by": sorted(se(ty))} for ty in best]
        q["witness_proves_minimum"] = len(best) == q["minimum"]
        print(label, qname, "min", q["minimum"], "witness size", len(best), [("/".join(ty)) for ty in best])
json.dump(R, open("results.json", "w"), indent=1, ensure_ascii=False)
