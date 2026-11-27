# The provably best 5 × 5 tile map of Germany's 16 states

**Result in one sentence:** a 5 × 5 tile map of the German states with a neighbour error of 13.5 and no state on the wrong side of another, proven optimal by exhaustive search for the measure defined here, on a 5 × 5 canvas and with zero flips; the widely used geofacet template scores 19 with 2 flips under the same measure.

Category: **new record, proven** (under the measure defined here). Date: 2026-11-27.

Web page (English and German): <https://zyric.de/research/germany-tile-map>, with a comparison of the layouts and every state's neighbour score.

```
·· ·· SH MV ··
·· HB HH ·· BE
·· ·· NI ST BB
·· NW HE TH SN
SL RP BW BY ··
```

## The scoring function (complete)

Input: a layout (one grid cell per state) and the geography (`results.json → geography`: 29 land borders and the centroid of each state in km, from Natural Earth 10m admin-1, public domain).

1. **Contact** of two cells p, q: 2 if they share an edge (|Δrow| + |Δcol| = 1), 1 if they share only a corner (|Δrow| = |Δcol| = 1), 0 otherwise.
2. **Neighbour error**, in half points, summed over all 120 unordered pairs of states:
   * the two states share a border: 2 − contact
   * they do not: contact

   The reported error is this sum divided by 2. (So a lost border costs 1, a border shown only by a corner ½, a false edge contact 1, a false corner contact ½.)
3. **Flip**: a pair whose centroids differ by more than 50 km north–south and whose tiles are in strictly reversed row order; likewise east–west and columns. A pair can contribute up to 2 flips.
4. **Tie** (tie-break only): such a pair drawn in the same row (column).
5. **Hard rules**: one cell per state; the occupied cells form one edge-connected piece; all cells inside the canvas.

Objective: minimise the error subject to flips ≤ F for a given canvas; among optimal layouts the published one has the fewest flips, then the fewest ties.

## Comparison with geofacet under identical conditions

`de_states_grid1` (https://github.com/hafen/grid-designer/blob/master/grids/de_states_grid1.csv) is scored by the same function, on the same border and centroid data, on the same 5 × 5 canvas. It is connected, so it satisfies the hard rules.

| layout (5 × 5) | error | flips | edge / corner / lost | false edge / false corner |
|---|---|---|---|---|
| geofacet de_states_grid1 | 19 | 2 | 13 / 11 / 5 | 6 / 5 |
| this work, zero flips | 13.5 | 0 | 18 / 7 / 4 | 1 / 10 |
| this work, flips unrestricted | 11.5 | 2 | see table below | |

The template's two flips are borderline: Schleswig-Holstein's centroid lies 55 km east of Hesse's and 54 km east of Baden-Württemberg's (threshold 50 km), and it is drawn one column to their left. With a threshold of 55 km or 60 km the template has no flips at all (`weights.json`).

## Does the lead hold under other rules?

The comparison above uses the measure defined in this experiment. `weights.py` re-scores the same two layouts under other weightings (results in `weights.json`; the base rule is cross-checked against `verify.py`). It searches nothing new: only under the base rule is this layout proven optimal; under the other weightings it is only better than the template, not proven best.

| rule | geofacet template | this layout |
|---|---|---|
| base rule (corner ½, lost border 1, false edge 1, false corner ½) | 19 | 13.5 |
| a corner does not count at all | 22 | 12 |
| a corner counts fully, like an edge | 16 | 15 |
| false contact weighted twice | 27.5 | 19.5 |
| missing border weighted twice | 29.5 | 21 |
| missing border weighted three times | 40 | 28.5 |

The lead holds in every row; with a corner counted fully it shrinks to one point.

`sens_check.py` goes one step further and repeats the complete search for the best 5 × 5 layout with zero flips under each setting (results in `sens_check.json`; for each row one search finds a layout at the value, a second proves that nothing lower exists):

| setting | best possible | this layout | template |
|---|---|---|---|
| as defined above | 13.5 | 13.5 (optimal) | 19 (2 flips) |
| corner contact counts as nothing | 12 | 12 (optimal) | 22 (2 flips) |
| corner contact counts in full | 9 | 15 | 16 (2 flips) |
| lost borders weigh double | 21 | 21 (optimal) | 29.5 (2 flips) |
| false contacts weigh double | 17 | 19.5 | 27.5 (2 flips) |
| only real borders count | 6 | 7.5 | 10.5 (2 flips) |
| flip threshold 25 km | 14 | 13.5 (1 flip) | 19 (3 flips) |
| flip threshold 75 km | 12.5 | 13.5 | 19 |
| flip threshold 100 km | 11.5 | 13.5 | 19 |

Scales differ from row to row; compare within a row only. Under 6 of the 8 other settings the best zero-flip layout is a different one; against the template this layout has fewer error points in every setting tried.

| flip threshold | template flips | this layout's flips |
|---|---|---|
| 50 km (the measure) | 2 | 0 |
| 55 km | 0 | 0 |
| 60 km | 0 | 0 |

## Is 13.5 the global minimum on 5 × 5?

* **With zero flips: yes.** No connected 5 × 5 layout without flips has an error below 13.5 (2 layouts reach it). Proven by `bnb2.cpp` and independently re-proven by `verify.py`.
* **Without the zero-flip condition: no.** One flip allows 12.0, two flips 11.5. On a 5x5 canvas no connected layout has a neighbour error of 11.0 or less, whatever the number of flips; 11.5 is attained with 2 flips (393,216,363 search nodes, 472 s and 510 s on two cores). So the unconditional minimum of the error alone is 11.5.
* This bound rests on bnb2.cpp alone; the zero-flip optima are re-proven by verify.py, and the flips<=6 bound was also obtained with the older bnb.cpp (weaker bound, 38,352,560 nodes).

## All canvases searched

| canvas (rows × cols) | flips allowed | flips used | neighbour error | edge / corner / lost (of 29 borders) | false edge / false corner | optimal layouts | search nodes | seconds |
|---|---|---|---|---|---|---|---|---|
| 4 × 4 | 3 | 3 | **19** | 18 / 7 / 4 | 6 / 11 | 1 | 136,183 | 0.25 |
| 4 × 4 | 6 | 5 | **17** | 19 / 7 / 3 | 5 / 11 | 1 | 1,212,729 | 2.17 |
| 4 × 5 | 0 | 0 | **15.5** | 19 / 8 / 2 | 4 / 11 | 1 | 6,856 | 0.01 |
| 4 × 5 | 2 | 2 | **15** | 18 / 7 / 4 | 3 / 9 | 3 | 224,571 | 0.65 |
| 4 × 5 | 3 | 3 | **14** | 18 / 8 / 3 | 3 / 8 | 1 | 533,273 | 1.77 |
| 4 × 5 | 6 | 6 | **12.5** | 17 / 8 / 4 | 2 / 5 | 3 | 2,957,276 | 10.24 |
| 5 × 4 | 0 | 0 | **15.5** | 16 / 8 / 5 | 3 / 7 | 6 | 8,635 | 0.02 |
| 5 × 4 | 2 | 2 | **15** | 16 / 7 / 6 | 3 / 5 | 1 | 243,372 | 0.51 |
| 5 × 4 | 3 | 3 | **14** | 17 / 9 / 3 | 3 / 7 | 1 | 548,879 | 1.35 |
| 5 × 4 | 6 | 6 | **13.5** | 18 / 8 / 3 | 3 / 7 | 1 | 4,321,579 | 14.88 |
| 4 × 6 | 0 | 0 | **12** | 17 / 8 / 4 | 1 / 6 | 1 | 16,233 | 0.08 |
| 4 × 6 | 1 | 1 | **11.5** | 19 / 7 / 3 | 1 / 8 | 1 | 79,200 | 0.4 |
| 6 × 4 | 0 | 0 | **13** | 17 / 7 / 5 | 1 / 7 | 1 | 40,205 | 0.17 |
| 6 × 4 | 4 | 4 | **12.5** | 18 / 7 / 4 | 1 / 8 | 2 | 4,111,016 | 15.58 |
| 5 × 5 | 0 | 0 | **13.5** | 18 / 7 / 4 | 1 / 10 | 2 | 48,490 | 0.11 |
| 5 × 5 | 1 | 1 | **12** | 17 / 8 / 4 | 1 / 6 | 1 | 143,444 | 0.47 |
| 5 × 5 | 2 | 2 | **11.5** | 19 / 7 / 3 | 1 / 8 | 1 | 534,915 | 2.26 |
| 7 × 4 | 0 | 0 | **12.5** | 16 / 8 / 5 | 1 / 5 | 1 | 125,353 | 0.35 |
| 7 × 4 | 1 | 1 | **12** | 18 / 6 / 5 | 0 / 8 | 2 | 393,417 | 1.47 |
| 7 × 4 | 6 | 5 | **11.5** | 20 / 6 / 3 | 0 / 11 | 1 | 35,361,999 | 159.06 |
| 6 × 5 | 0 | 0 | **12** | 18 / 6 / 5 | 0 / 8 | 2 | 162,651 | 0.76 |
| 6 × 5 | 2 | 2 | **11.5** | 19 / 7 / 3 | 1 / 8 | 1 | 2,168,003 | 9.61 |

Proofs that a looser flip limit does not help (search ended without finding a layout at or below the stated error):

| canvas | flips allowed | proven: no layout with error ≤ | search nodes | seconds |
|---|---|---|---|---|
| 4 × 4 | 0 | 40 | 884 | 0.0 |
| 4 × 4 | 1 | 40 | 9,279 | 0.02 |
| 4 × 4 | 2 | 40 | 48,311 | 0.1 |
| 4 × 4 | 4 | 18.5 | 355,568 | 0.63 |
| 5 × 4 | 1 | 15 | 55,400 | 0.12 |
| 5 × 4 | 4 | 13.5 | 1,135,958 | 3.57 |
| 4 × 5 | 1 | 15 | 46,436 | 0.1 |
| 4 × 5 | 4 | 13.5 | 1,124,111 | 3.89 |
| 5 × 5 | 3 | 11 | 1,171,964 | 5.08 |
| 5 × 5 | 4 | 11 | 2,821,314 | 11.89 |
| 5 × 5 | 6 | 11 | 10,049,119 | 41.84 |
| 6 × 4 | 1 | 12.5 | 144,295 | 0.56 |
| 6 × 4 | 2 | 12.5 | 585,517 | 2.0 |
| 6 × 4 | 3 | 12.5 | 1,685,671 | 6.26 |
| 6 × 4 | 6 | 12 | 12,255,406 | 47.21 |
| 4 × 6 | 2 | 11 | 294,986 | 1.18 |
| 4 × 6 | 3 | 11 | 836,897 | 3.69 |
| 4 × 6 | 4 | 11 | 2,035,714 | 8.7 |
| 4 × 6 | 6 | 11 | 7,219,708 | 30.11 |
| 6 × 5 | 1 | 11.5 | 493,292 | 2.49 |
| 6 × 5 | 3 | 11 | 4,776,994 | 22.82 |
| 6 × 5 | 4 | 11 | 11,754,397 | 57.74 |
| 6 × 5 | 6 | 11 | 45,126,679 | 219.97 |
| 7 × 4 | 2 | 11.5 | 1,223,996 | 5.22 |
| 7 × 4 | 3 | 11.5 | 3,669,367 | 16.35 |
| 7 × 4 | 4 | 11.5 | 8,994,019 | 40.48 |

A 4 × 4 canvas (no empty cell) admits no layout at all with fewer than 3 flips.

## Stricter north–south variant

The flip rule only forbids reversed order; two states may share a row even if one lies far north of the other. Variant rule: zero flips, **and** a state whose centroid lies more than X km further north must be in a strictly higher row (`search/bnb3.cpp`, `search/strict_run.py`).

| canvas | X (km) | neighbour error | result |
|---|---|---|---|
| 5 × 5 | 150 | **14** | proven minimum, re-proven by verify.py |
| 5 × 5 | 120 | **14.5** | proven minimum, re-proven by verify.py |
| 5 × 5 | 100 | none | impossible: six states lie pairwise more than 100 km apart north–south |
| 6 × 5 | 100 | **16** | proven minimum, re-proven by verify.py |
| 7 × 4 | 100 | **15.5** | proven minimum, re-proven by verify.py |

Truer positions cost neighbourhood: on 5 × 5 the error rises from 13.5 to 14 (X = 150 km) or 14.5 (X = 120 km). Grids: `grids/*_strict*km.csv`.

## Search tree and runtime

`search/bnb2.cpp`: depth-first branch and bound, one tree level per state.

* **Branching:** at each node, the unplaced state whose cheapest feasible cell is most expensive (ties: fewest feasible cells) is placed on every free cell, cheapest first.
* **Lower bound:** cost so far + Σ over unplaced states s of min over free cells q of [cost of s on q against all placed states + ½ · cheapest possible cost of s against its still unplaced true neighbours, given the number of free edge and corner cells around q]. The ½ prevents double counting of unplaced pairs. A branch is cut when the bound exceeds the best known value (so all optimal layouts are still found).
* **Flips:** a cell is infeasible for s if it would push the flip count over the limit.
* **Symmetry:** layouts are normalised to touch the top row and the left column (translations).
* **Connectedness** is tested at the leaves.
* **Runtime:** node counts and wall-clock seconds are in the tables above (g++ -O2, single core of a shared 2-core VM). `search/bnb.cpp` is the first version without the ½ term; it gives the same optima with 2–4 times more nodes.

## Verify

```
python3 verify.py            # scores, zero-flip proofs for all canvases and the strict north-south variants, about 13 minutes
python3 verify.py --full     # additionally re-proves the entries with flips > 0 (slow, pure Python)
python3 weights.py           # the comparison with the template under other weightings and flip thresholds (writes weights.json)
python3 sens_check.py        # re-proves the best zero-flip 5 x 5 value under each of the nine settings (about 13 minutes for the slowest)
```

Pure Python 3, no packages, shares no code with the search. It (A) re-scores every layout and the baseline, (B) proves with its own exhaustive search (different order: north to south; own bound) that no layout on the same canvas with at most the same flips has a smaller error, (C) checks that search against plain brute force over all 60,480 layouts of a six-state sub-map.

To reproduce the unrestricted 5 × 5 bound: `g++ -O2 -o bnb2 search/bnb2.cpp && ./bnb2 5 5 999 22 < search/inst_DE.txt` (about 15 core-minutes; prints `"best":-1`, i.e. nothing at or below 11.0).

## Use

`grids/*.csv` are in geofacet format (`row,col,code,name`): `facet_geo(~ state, grid = read.csv("grids/de_states_5x5_flips0.csv"))`.

## Limits

* The measure is a choice (corner = half, 50 km margin, centroids). The proof holds for it and nothing wider. See "Does the lead hold under other rules?" for how the comparison changes under other weightings.
* `verify.py` shares the geography (border list and centroids) with the search. An error in these data would affect both. The 29 land borders were also counted again by hand and match.
* A first formulation (corner contact = full contact, free canvas) produced scattered, unusable layouts and was discarded.
* Only one published template was available as data for comparison.
* No reader study.

## Sources

* geofacet / grid-designer: https://github.com/hafen/grid-designer
* G. McNeill, S. Hale, "Generating Tile Maps", Computer Graphics Forum 36(3), 2017
* W. Meulemans et al., "Small Multiples with Gaps", IEEE TVCG 23(1), 2017
* Natural Earth: https://github.com/nvkelso/natural-earth-vector

Licence: MIT (code and layouts). Natural Earth data is public domain; the geofacet grid is reproduced for comparison.
