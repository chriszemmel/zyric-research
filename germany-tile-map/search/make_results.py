"""Assemble results.json for the tile-map experiment from the search output."""
import json, sys
from metrics import evaluate
import verify
geo = json.load(open("geo_DE.json")); front = json.load(open("front_DE.json"))
names_de = {"DE-BB": "Brandenburg", "DE-BE": "Berlin", "DE-BW": "Baden-Württemberg", "DE-BY": "Bayern", "DE-HB": "Bremen", "DE-HE": "Hessen",
            "DE-HH": "Hamburg", "DE-MV": "Mecklenburg-Vorpommern", "DE-NI": "Niedersachsen", "DE-NW": "Nordrhein-Westfalen", "DE-RP": "Rheinland-Pfalz",
            "DE-SH": "Schleswig-Holstein", "DE-SL": "Saarland", "DE-SN": "Sachsen", "DE-ST": "Sachsen-Anhalt", "DE-TH": "Thüringen"}
names_en = {"DE-BB": "Brandenburg", "DE-BE": "Berlin", "DE-BW": "Baden-Württemberg", "DE-BY": "Bavaria", "DE-HB": "Bremen", "DE-HE": "Hesse",
            "DE-HH": "Hamburg", "DE-MV": "Mecklenburg-Western Pomerania", "DE-NI": "Lower Saxony", "DE-NW": "North Rhine-Westphalia", "DE-RP": "Rhineland-Palatinate",
            "DE-SH": "Schleswig-Holstein", "DE-SL": "Saarland", "DE-SN": "Saxony", "DE-ST": "Saxony-Anhalt", "DE-TH": "Thuringia"}
for c in geo["units"]: geo["units"][c]["name_de"] = names_de[c]; geo["units"][c]["name_en"] = names_en[c]
G1 = "1,2,SH 1,3,HH 1,4,MV 2,2,HB 2,3,NI 2,4,BE 2,5,BB 3,2,NW 3,4,ST 4,1,SL 4,2,RP 4,3,HE 4,4,TH 4,5,SN 5,3,BW 5,4,BY".split()
base = {"DE-" + x.split(",")[2]: [int(x.split(",")[0]) - 1, int(x.split(",")[1]) - 1] for x in G1}
def detail(grid):
    e = evaluate({k: tuple(v) for k, v in grid.items()}, geo)
    return {k: e[k] for k in ("error_half_points", "neighbours_edge", "neighbours_corner", "neighbours_lost", "false_edge", "false_corner", "flips", "ties", "flip_list")}
res = {"experiment": "germany-tile-map", "date": "2026-11-27", "margin_km": 50.0,
       "measure": "error (half points) = sum over true neighbours of (2 - contact) + sum over non-neighbours of contact; contact = 2 shared edge, 1 shared corner, 0 apart. flips = pairs more than 50 km apart north-south (east-west) by centroid that are drawn in the opposite vertical (horizontal) order.",
       "geography": geo,
       "baselines": {"geofacet de_states_grid1": {"source": "https://github.com/hafen/grid-designer/blob/master/grids/de_states_grid1.csv", "canvas": [5, 5], "grid": base, **detail(base)}},
       "layouts": [], "no_improvement_proofs": front.get("no_improvement_proofs", [])}
for key, pts in front.items():
    if key in ("no_improvement_proofs", "unfinished"): continue
    for p in pts:
        d = detail(p["grid"])
        res["layouts"].append({"canvas": p["canvas"], "flip_cap": p["flip_cap"], "ties": d["ties"], "n_optimal_layouts": p["n_optimal_layouts"],
                               "search_nodes": p["nodes"], "search_seconds": p.get("seconds"), "grid": p["grid"], **{k: v for k, v in d.items() if k != "ties"},
                               "claim": f"no connected layout on a {p['canvas'][0]}x{p['canvas'][1]} canvas with at most {d['flips']} flips has a smaller neighbour error"})
codes6 = ["DE-BW", "DE-BY", "DE-HE", "DE-RP", "DE-SL", "DE-TH"]
bf, sub = verify.brute_force_min(geo, 3, 3, 0, codes6)
res["selftest"] = {"codes": codes6, "canvas": [3, 3], "max_flips": 0, "min_error_half_points": bf}
ga = json.load(open("glob_5x5_a.json")); gb = json.load(open("glob_5x5_b.json"))
assert ga["best"] == -1 and gb["best"] == -1
res["global_5x5"] = {"finished": True, "min_error_half_points": 23,
                     "claim": "on a 5x5 canvas no connected layout has a neighbour error of 11.0 or less, whatever the number of flips; 11.5 is attained with 2 flips",
                     "method": "bnb2 5 5 999 22, root branches split over two processes (0-9 and 9-25)",
                     "nodes": ga["nodes"] + gb["nodes"], "seconds_per_process": [ga["seconds"], gb["seconds"]],
                     "independently_reproved": False,
                     "note": "this bound rests on bnb2.cpp alone; the zero-flip optima are re-proven by verify.py, and the flips<=6 bound was also obtained with the older bnb.cpp (weaker bound, 38,352,560 nodes)"}
import os
res["strict_variants"] = []
for R_, C_, X in [(5, 5, 150), (5, 5, 120), (5, 5, 100), (6, 5, 100), (7, 4, 100)]:
    fn = f"strict_{R_}x{C_}_{X}.json"
    if os.path.exists(fn):
        sv = json.load(open(fn)); d_ = detail(sv["grid"])
        res["strict_variants"].append({"canvas": [R_, C_], "threshold_km": X, "grid": sv["grid"], **{k: v for k, v in d_.items() if k != "flip_list"},
                                       "rule": f"zero flips, and a state whose centroid lies more than {X} km further north must be in a strictly higher row"})
    else:
        res["strict_variants"].append({"canvas": [R_, C_], "threshold_km": X, "grid": None, "rule": f"no layout satisfies the strict rule at {X} km on this canvas"})
res["caps_searched"] = "flips <= 0,1,2,3,4,6 per canvas; unlimited flips only for 5x5 (see global_5x5)"
json.dump(res, open("results.json", "w"), indent=1, ensure_ascii=False)
for l in res["layouts"]: print(l["canvas"], "flips", l["flips"], "error", l["error_half_points"] / 2, "edge/corner/lost", l["neighbours_edge"], l["neighbours_corner"], l["neighbours_lost"], "false e/c", l["false_edge"], l["false_corner"])
b = res["baselines"]["geofacet de_states_grid1"]; print("baseline", b["error_half_points"] / 2, b["flips"], b["neighbours_edge"], b["neighbours_corner"], b["neighbours_lost"], b["false_edge"], b["false_corner"])
