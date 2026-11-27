"""Smallest sets of attack types that hit everything super-effectively. Exhaustive over all
subsets of attack types (at most 2^18 = 262,144), for the type chart of each generation.
Data: PokeAPI CSV files (type_efficacy, type_efficacy_past, pokemon_types, pokemon_types_past,
pokemon, pokemon_species).  Usage: python search.py <csv_dir>  ->  results.json"""
import csv, json, sys, itertools, os
D = sys.argv[1]
def rows(name):
    with open(os.path.join(D, name + ".csv"), encoding="utf-8") as fh: return list(csv.DictReader(fh))
TYPES = {int(r["id"]): r["identifier"] for r in rows("types") if int(r["id"]) <= 18}
INTRO = {int(r["id"]): int(r["generation_id"]) for r in rows("types") if int(r["id"]) <= 18}
DE = {"normal": "Normal", "fighting": "Kampf", "flying": "Flug", "poison": "Gift", "ground": "Boden", "rock": "Gestein", "bug": "Käfer", "ghost": "Geist",
      "steel": "Stahl", "fire": "Feuer", "water": "Wasser", "grass": "Pflanze", "electric": "Elektro", "psychic": "Psycho", "ice": "Eis", "dragon": "Drache",
      "dark": "Unlicht", "fairy": "Fee"}
cur = {(int(r["damage_type_id"]), int(r["target_type_id"])): int(r["damage_factor"]) for r in rows("type_efficacy")}
past = [(int(r["damage_type_id"]), int(r["target_type_id"]), int(r["damage_factor"]), int(r["generation_id"])) for r in rows("type_efficacy_past")]
def chart(gen):
    """factor (in percent) attack type a vs defending type d, as valid in generation gen."""
    types = [t for t in sorted(TYPES) if INTRO[t] <= gen]
    c = {(a, d): cur[a, d] for a in types for d in types}
    for a, d, f, g in sorted(past, key=lambda x: -x[3]):       # a past row holds up to and including generation g
        if gen <= g and (a, d) in c: c[a, d] = f
    return types, c
# typings that exist among Pokemon (default forms and all other forms), with the generation they appeared in
species_gen = {int(r["id"]): int(r["generation_id"]) for r in rows("pokemon_species")}
pk = {int(r["id"]): int(r["species_id"]) for r in rows("pokemon")}
cur_types = {}
for r in rows("pokemon_types"): cur_types.setdefault(int(r["pokemon_id"]), {})[int(r["slot"])] = int(r["type_id"])
past_types = {}
for r in rows("pokemon_types_past"): past_types.setdefault((int(r["pokemon_id"]), int(r["generation_id"])), {})[int(r["slot"])] = int(r["type_id"])
def typing_in(pid, gen):
    cands = sorted(g for (p, g) in past_types if p == pid and g >= gen)
    t = past_types[pid, cands[0]] if cands else cur_types[pid]
    return tuple(sorted(t.values()))
def existing(gen, latest):
    out = {}
    for pid, sid in pk.items():
        if pid not in cur_types: continue
        if pid > 10000 and not latest: continue                 # megas, regional and other forms: only counted for the latest chart
        if species_gen[sid] > gen: continue
        ty = typing_in(pid, gen)
        if any(t not in TYPES or INTRO[t] > gen for t in ty): continue
        out[ty] = out.get(ty, 0) + 1
    return out

def analyse(gen, latest=False, extra_attacks=None):
    types, c = chart(gen); n = len(types); idx = {t: i for i, t in enumerate(types)}
    attacks = [(TYPES[a], {d: c[a, d] for d in types}) for a in types]
    if extra_attacks: attacks += extra_attacks(types, c)
    singles = [(t,) for t in types]; pairs = list(itertools.combinations(types, 2))
    ex = existing(gen, latest)
    def mult(att, ty):
        m = 1.0
        for t in ty: m *= att[t] / 100
        return m
    def masks(targets, thr):
        # for each target: bitmask of attacks that reach the threshold
        return [sum(1 << i for i, (_, att) in enumerate(attacks) if mult(att, ty) >= thr) for ty in targets]
    def min_cover(tmasks):
        A = len(attacks)
        if any(m == 0 for m in tmasks): return None, []
        for k in range(1, A + 1):
            sols = []
            for comb in itertools.combinations(range(A), k):
                s = 0
                for i in comb: s |= 1 << i
                if all(m & s for m in tmasks): sols.append(comb)
            if sols: return k, sols
    def best_k(tmasks, weights, k):
        A = len(attacks); best = -1; sols = []
        for comb in itertools.combinations(range(A), k):
            s = 0
            for i in comb: s |= 1 << i
            v = sum(w for m, w in zip(tmasks, weights) if m & s)
            if v > best: best, sols = v, [comb]
            elif v == best: sols.append(comb)
        return best, sols
    names = [a for a, _ in attacks]
    res = {"generation": gen, "types": [TYPES[t] for t in types], "attacks": names, "n_single": len(singles), "n_pairs": len(pairs),
           "n_existing_typings": len(ex), "n_pokemon_counted": sum(ex.values()),
           "chart_percent": {TYPES[a]: {TYPES[d]: c[a, d] for d in types} for a in types}, "questions": {}}
    sets = {"single types": singles, "all single and dual typings": singles + pairs, "typings that exist among Pokémon": sorted(ex)}
    for label, targets in sets.items():
        for thr, tname in ((2.0, "super-effective"), (1.0, "at least neutral")):
            tm = masks(targets, thr)
            k, sols = min_cover(tm)
            unhittable = [[TYPES[t] for t in ty] for ty, m in zip(targets, tm) if m == 0]
            res["questions"][f"{label} | {tname}"] = {"targets": len(targets), "minimum": k, "n_optimal_sets": len(sols),
                                                       "optimal_sets": [[names[i] for i in s] for s in sols][:400], "cannot_be_hit": unhittable}
    # best sets of 1..6 attack types by number of typings hit super-effectively
    res["best_k"] = {}
    for label, targets, weights in (("all single and dual typings", singles + pairs, None), ("typings that exist among Pokémon", sorted(ex), None),
                                     ("Pokémon (each form counted once)", sorted(ex), [ex[t] for t in sorted(ex)])):
        tm = masks(targets, 2.0); w = weights or [1] * len(targets)
        res["best_k"][label] = {}
        for k in range(1, 7):
            v, sols = best_k(tm, w, k)
            res["best_k"][label][str(k)] = {"hit": v, "of": sum(w), "n_best_sets": len(sols), "best_sets": [[names[i] for i in s] for s in sols][:50]}
    res["existing_typings"] = [{"types": [TYPES[t] for t in ty], "pokemon": cnt} for ty, cnt in sorted(ex.items())]
    return res

def freeze_dry(types, c):
    ice = next(t for t in types if TYPES[t] == "ice"); water = next(t for t in types if TYPES[t] == "water")
    att = {d: c[ice, d] for d in types}; att[water] = 200
    return [("freeze-dry (ice move, super-effective on water)", att)]

if __name__ == "__main__":
    out = {"experiment": "pokemon-type-coverage", "source": "PokeAPI CSV data, https://github.com/PokeAPI/pokeapi (data/v2/csv)", "names_de": DE, "charts": {}}
    for label, gen, latest in (("gen1", 1, False), ("gen2-5", 5, False), ("gen6+", 9, True)):
        r = analyse(gen, latest); out["charts"][label] = r
        for q, v in r["questions"].items(): print(label, "|", q, "→ min", v["minimum"], "sets", v["n_optimal_sets"], "unhittable", len(v["cannot_be_hit"]), v["optimal_sets"][:2])
        for lab in r["best_k"]: print("   best4", lab, r["best_k"][lab]["4"]["hit"], "/", r["best_k"][lab]["4"]["of"], r["best_k"][lab]["4"]["best_sets"][:2])
    r = analyse(9, True, freeze_dry)
    out["with_freeze_dry"] = {q: v for q, v in r["questions"].items() if "super-effective" in q}
    for q, v in out["with_freeze_dry"].items(): print("freeze-dry |", q, "→ min", v["minimum"], "sets", v["n_optimal_sets"], v["optimal_sets"][:2])
    json.dump(out, open("results.json", "w"), indent=1, ensure_ascii=False)
