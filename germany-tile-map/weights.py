#!/usr/bin/env python3
"""How robust is the lead of the published 5 x 5 layout over the geofacet template?

The headline result (error 13.5 against 19) uses the measure defined in README.md. This script
re-scores the same two layouts under other weightings and other flip thresholds. It does NOT
search for new layouts: under every weighting other than the base rule the published layout is
only compared with the template, it is not proven optimal.

Pure Python 3, no packages. Reads results.json (layouts and geography), writes weights.json.
The base rule is cross-checked against score() in verify.py.

Usage: python weights.py [results.json] [weights.json]
"""
import itertools, json, sys

import verify  # the independent checker; used only to cross-check the base rule


def contact(p, q):
    dr = abs(p[0] - q[0]); dc = abs(p[1] - q[1])
    return "edge" if dr + dc == 1 else ("corner" if dr == 1 and dc == 1 else "apart")


# One weighting = the penalty in points for each case. The base rule (README.md):
# true neighbours: edge 0, corner only 0.5, apart (border lost) 1;
# non-neighbours: edge (false edge) 1, corner (false corner) 0.5, apart 0.
BASE = {"nb_corner": 0.5, "nb_apart": 1.0, "non_edge": 1.0, "non_corner": 0.5}

WEIGHTINGS = [
    ("base rule", "Basisregel", BASE),
    ("a corner does not count at all", "Ecke zählt gar nicht",
     {"nb_corner": 1.0, "nb_apart": 1.0, "non_edge": 1.0, "non_corner": 0.0}),
    ("a corner counts fully, like an edge", "Ecke zählt voll",
     {"nb_corner": 0.0, "nb_apart": 1.0, "non_edge": 1.0, "non_corner": 1.0}),
    ("false contact weighted twice", "Falsche Berührung doppelt gewichtet",
     {"nb_corner": 0.5, "nb_apart": 1.0, "non_edge": 2.0, "non_corner": 1.0}),
    ("missing border weighted twice", "Fehlende Grenze doppelt gewichtet",
     {"nb_corner": 1.0, "nb_apart": 2.0, "non_edge": 1.0, "non_corner": 0.5}),
    ("missing border weighted three times", "Fehlende Grenze dreifach gewichtet",
     {"nb_corner": 1.5, "nb_apart": 3.0, "non_edge": 1.0, "non_corner": 0.5}),
]


def error(layout, geo, w):
    nb = {frozenset(e) for e in geo["adjacent"]}
    total = 0.0
    for a, b in itertools.combinations(sorted(geo["units"]), 2):
        c = contact(layout[a], layout[b])
        if frozenset((a, b)) in nb:
            total += {"edge": 0.0, "corner": w["nb_corner"], "apart": w["nb_apart"]}[c]
        else:
            total += {"edge": w["non_edge"], "corner": w["non_corner"], "apart": 0.0}[c]
    return total


def flips(layout, geo, margin_km):
    """Pairs more than margin_km apart by centroid (north-south or east-west) drawn in reversed order."""
    U = geo["units"]; out = []
    for a, b in itertools.combinations(sorted(U), 2):
        north = U[a]["y_km"] - U[b]["y_km"]; east = U[a]["x_km"] - U[b]["x_km"]
        down = layout[a][0] - layout[b][0]; right = layout[a][1] - layout[b][1]
        if abs(north) > margin_km and down != 0 and (north > 0) == (down > 0):
            out.append([a, b, "north-south", round(abs(north), 1)])
        if abs(east) > margin_km and right != 0 and (east > 0) == (right < 0):
            out.append([a, b, "east-west", round(abs(east), 1)])
    return out


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    dst = sys.argv[2] if len(sys.argv) > 2 else "weights.json"
    R = json.load(open(src, encoding="utf-8"))
    geo = R["geography"]
    template = R["baselines"]["geofacet de_states_grid1"]["grid"]
    ours = next(l for l in R["layouts"] if l["canvas"] == [5, 5] and l["flip_cap"] == 0)["grid"]

    # cross-check the base rule and the 50 km flips against verify.py
    for name, lay in (("template", template), ("ours", ours)):
        e2, f, _, _ = verify.score(lay, geo)
        assert abs(error(lay, geo, BASE) - e2 / 2) < 1e-9, name
        assert len(flips(lay, geo, 50.0)) == f, name

    rows = []
    for en, de, w in WEIGHTINGS:
        t, o = error(template, geo, w), error(ours, geo, w)
        rows.append({"rule_en": en, "rule_de": de, "weights": w, "template": t, "this_layout": o,
                     "lead": t - o, "this_layout_proven_optimal": w == BASE})
    thresholds = []
    for km in (50, 55, 60):
        tf, of = flips(template, geo, km), flips(ours, geo, km)
        thresholds.append({"margin_km": km, "template_flips": len(tf), "template_flipped_pairs": tf,
                           "this_layout_flips": len(of)})

    out = {"experiment": "germany-tile-map, robustness of the comparison",
           "note": "Only the base rule with a 50 km flip margin is the measure under which the layout is proven optimal. "
                   "The other rows compare the same two layouts; they are not optimality results.",
           "weightings": rows, "flip_margins": thresholds}
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in rows:
        print(f"{r['rule_en']:40s} template {r['template']:5.1f}   this layout {r['this_layout']:5.1f}")
    for t in thresholds:
        print(f"flip margin {t['margin_km']} km: template {t['template_flips']} flips, this layout {t['this_layout_flips']}")


if __name__ == "__main__":
    main()
