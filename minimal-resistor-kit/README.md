# Minimal resistor kit

**Result in one sentence:** of the 24 standard (E24) resistor values per decade you only need 9 (1, 1.2, 1.5, 1.8, 3.9, 4.3, 4.7, 5.6, 9.1); every other value is an exact series or parallel combination of two of them, and an exhaustive search over all 735,471 selections of 8 proves that 8 cannot do it.

Category: **new question with first results** (proven minima for repeating kits; best-found kits for the full range 1 Ω – 9.1 MΩ). Date: 2026-11-27.

Web page (English and German): <https://zyric.de/research/minimal-resistor-kit>, with every recipe and a shopping list for each kit.

## Problem

The E24 series has 24 values per decade (1.0, 1.1, 1.2 … 9.1), 168 values from 1 Ω to 9.1 MΩ. A missing value can be built from two others. How few values must be stocked so that *every* standard value is still available?

## Rules (all allowed circuits)

A target counts as covered if it is a kit value or the value of one of these networks of kit resistors:

| parts | networks |
|---|---|
| 1 | `a` |
| 2 | `a + b` (series), `a ∥ b` (parallel) |
| 3 | `a + b + c`, `a ∥ b ∥ c`, `(a + b) ∥ c`, `(a ∥ b) + c` |

These are all series-parallel networks of up to three resistors. The same value may be used more than once. A network *N* realises target *T* at tolerance ε iff |N − T| ≤ ε·T, evaluated with exact rational arithmetic. ε = 0 means exact.

* **Repeating kit:** a set of mantissas that is present in every decade. Helpers may come from up to 4 decades above or below the target's decade.
* **Full-range kit:** any subset of the 168 values; targets are all 168 values; helpers must be in the kit.

## Results

### Exact and approximate solutions, repeating kits (proven minima, values per decade)

| deviation | 2 parts, series or parallel | 2 parts, parallel only | 2 parts, series only | 3 parts, series or parallel | 3 parts, parallel only | 2 parts, helpers inside 1 Ω–9.1 MΩ |
|---|---|---|---|---|---|---|
| exact | **9** | 18 | 10 | **4** | 16 | 11 |
| 0.5 % | **7** | 9 | 9 | **3** | 5 | 10 |
| 1 % | **6** | 8 | 7 | **3** | 4 | 8 |
| 2 % | **5** | 6 | 6 | **2** | 3 | 6 |
| 3 % | **4** | 6 | 6 | **2** | 3 | 5 |
| 4 % | **4** | 5 | 5 | **2** | 3 | 5 |
| 5 % | **3** | 5 | 5 | **2** | 3 | 4 |

Row "exact" is ε = 0; all other rows are approximate. Every entry is a proven minimum: all selections with one mantissa fewer were enumerated and fail (`verify.py` repeats this).
Published kits (the full lists of all optimal sets are in `results.json`):

* exact, 2 parts: 1, 1.2, 1.5, 1.8, 3.9, 4.3, 4.7, 5.6, 9.1 (the only optimal set)
* 1 %, 2 parts: 1, 1.2, 1.5, 1.8, 4.3, 5.6 (worst deviation 0.645 %; 160 optimal sets)
* 5 %, 2 parts: 1.3, 2.2, 3.6 (worst deviation 4.956 %; the only optimal set)
* exact, 3 parts: 1, 1.6, 3, 3.6 (5 optimal sets)

### Full-range kits, 1 Ω – 9.1 MΩ (best found, not proven minimal)

| kit | deviation allowed | worst deviation of any recipe | max parts | values (of 168) | targets with 1 / 2 / 3 parts | status |
|---|---|---|---|---|---|---|
| exact, two parts | exact | 0.000 % | 2 | **67** | 67 / 101 / 0 | best found |
| 1 %, two parts | 1 % | 1.000 % | 2 | **40** | 40 / 128 / 0 | best found |
| 4 %, two parts | 4 % | 4.000 % | 2 | **27** | 27 / 141 / 0 | best found |
| 5 %, two parts | 5 % | 4.956 % | 2 | **24** | 24 / 144 / 0 | best found |
| exact, three parts | exact | 0.000 % | 3 | **30** | 30 / 42 / 96 | best found |
| 4 %, three parts | 4 % | 4.000 % | 3 | **14** | 14 / 55 / 99 | best found |
| 4 %, three parts, parallel only (rules of the 2011 result) | 4 % | 3.917 % | 3 | **26** | 26 / 68 / 74 | best found |

Recipes for all 168 targets of each kit: `recipes/`. The 14-value kit (4 %, three parts) is `1.5R, 4.7R, 13R, 100R, 130R, 1k, 1.3k, 10k, 27k, 130k, 430k, 2M, 2.4M, 3.6M`.

### Comparison with the 2011 result

Published (Hackaday, 28 Sep 2011, work by "Devbisme"): 19 values reach 159 of 168 standard values within ±4 %, one to three resistors, parallel only. The 19 values are not listed in the article and the original blog post is no longer online, so the claim itself could not be re-checked. Assumptions made here: the 168 values are E24 from 1 Ω to 9.1 MΩ, kit values are E24, ±4 % refers to the nominal value.

| rules | values | targets reached | status |
|---|---|---|---|
| 2011: parallel only, ≤ 3 parts, ±4 % (published) | 19 | 159 / 168 | as reported, not verifiable |
| same rules, this work, at most 19 values | 19 | 151 / 168 | best found |
| same rules, this work, at least 159 targets | 21 | 159 / 168 | best found |
| same rules, this work, all targets | 26 | 168 / 168 | best found |
| series also allowed, ≤ 3 parts, ±4 % | 14 | 168 / 168 | best found |

**Under identical rules this work does not beat the 2011 figure.** With 19 values the search here reaches 151 of 168 targets (published: 159); to reach 159 it needs 21 values (published: 19). Either the published kit is better than what this search found, or the published rules differ in a detail that the article does not state. The improvement in the last row comes from additionally allowing series connections.

## Verify

```
python3 verify.py            # everything, about 2 minutes
python3 verify.py --quick    # skips the three-part series/parallel minimality proofs, about 1 minute
```

Pure Python 3, no packages, does not import the search code. It (A) recomputes every recipe of every full-range kit with exact fractions and checks the tolerance, (B) for every repeating-kit claim enumerates all selections with one mantissa fewer and confirms that none works, and recounts the optimal sets, (C) compares the method with a naive direct simulation on a small case (E6).

## Reproduce the search

```
pip install ortools
cd search
python3 final.py        # repeating kits: exhaustive, writes results_repeating.json (about 15 minutes)
python3 finite.py 0 2 sp 300 10,12,15,18,39,43,47,56,91    # a full-range kit: tolerance, parts, mode, seconds, warm-start mantissas
python3 assemble.py     # merges everything into results.json
```

## Limits

* Two or three parts instead of one: more joints, more space; in mass production placement cost usually outweighs stock savings.
* "Per decade" figures hold where helper values a few decades away exist. At the ends of a real range extra values are needed; the full-range kits include them.
* Full-range kits are best found. The solver's lower bounds are weak (LP relaxation near zero), so no optimality claim is made for them.
* Tolerances refer to nominal values. Component tolerance comes on top; two parts of tolerance t in series or parallel still give at most t.
* Only E24 targets and E24 kit values were examined.

## Files

`results.json` (all results, all optimal sets, recipes) · `recipes/*.txt` (readable recipe tables) · `verify.py` · `search/` · `LICENSE` (MIT)

## Sources

* IEC 60063; overview: https://en.wikipedia.org/wiki/E_series_of_preferred_numbers
* M. Szczys, "Which resistor values should you order for all circumstances?", Hackaday, 28 Sep 2011: https://hackaday.com/2011/09/28/which-resistor-values-should-you-order-for-all-circumstances/
* B. B. Babani, Resistor Selection Handbook: https://worldradiohistory.com/UK/Bernards-And-Babani/Babani/28-Babani-Resistor-selection-handbook.pdf
