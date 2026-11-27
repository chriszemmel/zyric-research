#!/usr/bin/env python3
"""Independent checker for the VIER results. Pure Python 3. Own number-word builder (table
driven, written separately from vier.py), then:
 A. every number from 0 to 1,000,000 is followed to its end: always 4;
 B. the published statistics (steps, first numbers, shortest and longest words) are recounted;
 C. the bound that carries the claim to all numbers below 10^24 is recomputed.
Usage: python verify.py [results.json]"""
import json, sys
E = "null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn".split()
Z = {2: "zwanzig", 3: "dreißig", 4: "vierzig", 5: "fünfzig", 6: "sechzig", 7: "siebzig", 8: "achtzig", 9: "neunzig"}
def two(n, last):                      # 1..99
    if n == 1: return "eins" if last else "ein"
    if n < 20: return E[n]
    z, e = divmod(n, 10)
    return Z[z] if e == 0 else ("ein" if e == 1 else E[e]) + "und" + Z[z]
def three(n, last, ein):               # 1..999
    h, r = divmod(n, 100); s = ""
    if h: s = ("ein" if (h == 1 and ein) else ("" if h == 1 else E[h])) + "hundert"
    return s + (two(r, last) if r else "")
def word(n, ein):
    if n == 0: return "null"
    tsd, rest = divmod(n, 1000); mio, tsd = divmod(tsd, 1000); s = ""
    if mio: s += "eineMillion" if mio == 1 else three(mio, False, ein) + "Millionen"
    if tsd: s += ("ein" if (tsd == 1 and ein) else ("" if tsd == 1 else three(tsd, False, ein))) + "tausend"
    if rest: s += three(rest, True, ein)
    return s
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results.json", encoding="utf-8"))
for conv, e in R["conventions"].items():
    ein = conv.startswith("einhundert"); N = e["checked_up_to"]
    L = [len(word(n, ein)) for n in range(N + 1)]
    assert L[:400] == e["letters_first_400"]
    steps = [None] * (N + 1); steps[4] = 0
    for n in range(N + 1):
        path = []; x = n
        while steps[x] is None:
            assert x not in path, ("cycle other than 4", n); path.append(x); x = L[x]
        for i, p in enumerate(reversed(path)): steps[p] = steps[x] + i + 1
    assert [n for n in range(N + 1) if L[n] == n] == [4] == e["fixed_points"]
    first = {}
    for n in range(N + 1): first.setdefault(steps[n], n)
    assert {str(k): v for k, v in first.items()} == e["first_number_with_steps"] and max(steps) == e["max_steps"]
    hist = {}
    for n in range(1, N + 1): hist[str(steps[n])] = hist.get(str(steps[n]), 0) + 1
    assert hist == e["steps_histogram_1_to_limit"]
    assert max(L) == e["longest_word_up_to_limit"]["letters"] and min(L) == 3 and [n for n in range(N + 1) if L[n] == 3] == [11]
    g3 = max(len(three(g, False, ein)) for g in range(1, 1000))
    assert g3 == e["bound"]["longest_three_digit_group"] and 8 * (g3 + e["bound"]["longest_scale_word"]) == e["bound"]["letters_at_most"] < N
    worst_big = 1 + max(steps[:e["bound"]["letters_at_most"] + 1])
    print(f"OK '{conv}': 0..{N:,} all end at 4; only 4 equals its own letter count; at most {max(steps)} steps up to {N:,}, "
          f"at most {worst_big} steps for any number below 10^24; 'elf' is the only word with 3 letters")
print("ALL CHECKS PASSED")
