"""Assemble results.json: repeating kits (proven), in-range repeating kits (proven), finite kits (best found)."""
import json, glob
from fractions import Fraction
from common import E24, values, fmt
from engine import networks, hits
from periodic2 import build_terms, smallest
res = json.load(open("results_repeating.json"))
res.update({"experiment": "minimal-resistor-kit", "date": "2026-11-27",
            "targets_finite": "the 168 E24 values from 1.0 ohm to 9.1 Mohm"})
# in-range repeating kits (kit confined to the same 7 decades), two parts, series/parallel
res["repeating_in_range"] = []
targets = values()
for tol in ["0", "1/200", "1/100", "2/100", "3/100", "4/100", "5/100"]:
    terms = build_terms(targets, range(7), Fraction(tol), 2, "sp")
    size, sols = smallest(terms)
    res["repeating_in_range"].append({"tolerance": tol, "max_parts": 2, "mode": "sp", "min_mantissas": size, "kit_size": 7 * size,
                                      "n_optimal_sets": len(sols), "optimal_sets": [[E24[i] for i in range(24) if s >> i & 1] for s in sols]})
    print("in-range", tol, size, len(sols))
def witness(kit, k, mode, tol):
    ts = sorted(targets); best = {}
    for num, den, mem, form in networks(sorted(kit), k, mode):
        for t in hits(num, den, ts, tol):
            key = (len(mem), abs(Fraction(num, den) - t) / t)
            if t not in best or key < best[t][0]: best[t] = (key, {"formula": form, "values": list(mem)})
    return best
spec = [("finite_0_2_sp.json", "exact, two parts"), ("finite_1_100_2_sp.json", "1 %, two parts"), ("finite_4_100_2_sp_0.json", "4 %, two parts"),
        ("finite_5_100_2_sp.json", "5 %, two parts"), ("finite_0_3_sp_0.json", "exact, three parts"), ("finite_4_100_3_sp_0.json", "4 %, three parts"),
        ("finite_4_100_3_p.json", "4 %, three parts, parallel only (rules of the 2011 result)")]
res["finite_kits"] = []
for fn, name in spec:
    d = json.load(open(fn)); tol = Fraction(d["tol"])
    w = witness(d["kit"], d["k"], d["mode"], tol)
    assert len(w) == 168, (fn, len(w))
    parts = [w[t][0][0] for t in targets]
    res["finite_kits"].append({"name": name, "tolerance": d["tol"], "max_parts": d["k"], "mode": d["mode"], "size": len(d["kit"]),
                               "status": "best found, not proven minimal", "kit": d["kit"], "kit_readable": [fmt(v) for v in d["kit"]],
                               "targets_by_parts": {str(i): parts.count(i) for i in (1, 2, 3) if parts.count(i)},
                               "worst_error": float(max(w[t][0][1] for t in targets)),
                               "witness": {str(t): w[t][1] for t in targets}})
    print(name, len(d["kit"]), res["finite_kits"][-1]["targets_by_parts"])
import os
cands159 = [json.load(open(f)) for f in ("finite_4_100_3_p_9.json", "finite_4_100_3_p_9_0.json") if os.path.exists(f)]
d = min(cands159, key=lambda x: x["size"])
d19 = json.load(open("finite_4_100_3_p_168_19.json"))
res["comparison_2011"] = {
    "published": {"source": "Hackaday, 28 Sep 2011, reporting work by 'Devbisme'", "url": "https://hackaday.com/2011/09/28/which-resistor-values-should-you-order-for-all-circumstances/",
                  "values": 19, "targets_reached": 159, "of": 168, "tolerance": "4/100", "max_parts": 3, "topologies": "parallel only",
                  "note": "the 19 values are not given in the article and the original blog post is offline, so the claim could not be re-checked"},
    "assumptions": "168 targets = E24 from 1.0 ohm to 9.1 Mohm; kit values from the same 168; 4 % of the nominal target",
    "ours_same_rules_19_values": {"values": len(d19["kit"]), "kit": d19["kit"], "uncovered": d19["uncovered"], "reached": 168 - len(d19["uncovered"]), "status": "best found (CP-SAT, 420 s)"},
    "ours_same_rules_159_of_168": {"values": len(d["kit"]), "kit": d["kit"], "uncovered": d["uncovered"], "status": "best found (CP-SAT, up to 420 s)"},
    "ours_same_rules_all_168": {"values": 26, "see_finite_kit": "4 %, three parts, parallel only (rules of the 2011 result)"},
    "ours_series_allowed_all_168": {"values": 14, "see_finite_kit": "4 %, three parts"}}
c = res["comparison_2011"]
c["verdict"] = (f"With 19 values the search here reaches {c['ours_same_rules_19_values']['reached']} of 168 targets (published: 159); to reach 159 it needs "
                f"{c['ours_same_rules_159_of_168']['values']} values (published: 19). Either the published kit is better than what this search found, or the "
                f"published rules differ in a detail that the article does not state.")
json.dump(res, open("results.json", "w"), indent=1)
print("written")
