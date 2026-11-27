"""Why every number ends at VIER: write a number as a German word, count the letters, repeat.
Exact results for the chain n -> letters(n).  Usage: python vier.py -> results.json"""
import json
ONES = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf", "dreizehn", "vierzehn",
        "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"]
TENS = ["", "", "zwanzig", "dreißig", "vierzig", "fünfzig", "sechzig", "siebzig", "achtzig", "neunzig"]
BIG = [("Million", "Millionen"), ("Milliarde", "Milliarden"), ("Billion", "Billionen"), ("Billiarde", "Billiarden"), ("Trillion", "Trillionen"), ("Trilliarde", "Trilliarden")]
def below_1000(n, final=True, with_ein=True):
    """n in 1..999. final: this group ends the word (then 1 is 'eins', else 'ein')."""
    out = ""
    h, r = divmod(n, 100)
    if h: out += (("ein" if with_ein else "") if h == 1 else ONES[h]) + "hundert"
    if r == 0: return out
    if r == 1: return out + ("eins" if final else "ein")
    if r < 20: return out + ONES[r]
    t, o = divmod(r, 10)
    if o == 0: return out + TENS[t]
    return out + ("ein" if o == 1 else ONES[o]) + "und" + TENS[t]
def zahlwort(n, with_ein=True):
    """German number word, written as one string without spaces. with_ein: 'einhundert', 'eintausend' (else 'hundert', 'tausend')."""
    if n == 0: return "null"
    parts = []; groups = []
    while n: n, g = divmod(n, 1000); groups.append(g)
    assert len(groups) <= 2 + len(BIG)
    for i in range(len(groups) - 1, -1, -1):
        g = groups[i]
        if g == 0: continue
        if i >= 2:
            sg, pl = BIG[i - 2]
            parts.append(("eine" + sg) if g == 1 else below_1000(g, final=False, with_ein=with_ein) + pl)
        elif i == 1:
            parts.append((("ein" if with_ein else "") if g == 1 else below_1000(g, final=False, with_ein=with_ein)) + "tausend")
        else:
            parts.append(below_1000(g, final=True, with_ein=with_ein))
    return "".join(parts)
def letters(n, with_ein=True): return len(zahlwort(n, with_ein))
def chain(n, with_ein=True):
    out = [n]
    while True:
        m = letters(out[-1], with_ein)
        if m in out: out.append(m); return out
        out.append(m)
if __name__ == "__main__":
    assert zahlwort(21) == "einundzwanzig" and zahlwort(101) == "einhunderteins" and zahlwort(1001) == "eintausendeins" and zahlwort(1000000) == "eineMillion"
    assert zahlwort(2300017) == "zweiMillionendreihunderttausendsiebzehn" and zahlwort(777) == "siebenhundertsiebenundsiebzig" and zahlwort(16) == "sechzehn"
    res = {"experiment": "vier", "conventions": {}}
    for conv, we in (("einhundert / eintausend", True), ("hundert / tausend", False)):
        N = 10 ** 6
        L = [letters(n, we) for n in range(N + 1)]
        fixed = [n for n in range(N + 1) if L[n] == n]
        steps = [0] * (N + 1); end = [0] * (N + 1)
        # everything below 400 first
        def run(n):
            seen = []; x = n
            while x not in seen: seen.append(x); x = L[x]
            return seen, x
        cycles = set()
        for n in range(N + 1):
            seen, x = run(n) if n < 400 else (None, None)
            if n < 400:
                cyc = tuple(sorted(seen[seen.index(x):])); cycles.add(cyc); steps[n] = seen.index(x); end[n] = min(cyc)
            else:
                steps[n] = 1 + steps[L[n]]; end[n] = end[L[n]]
        maxlen = max(L); argmax = L.index(maxlen)
        first_with_steps = {}
        for n in range(N + 1):
            if steps[n] not in first_with_steps: first_with_steps[steps[n]] = n
        hist = {}
        for n in range(1, N + 1): hist[steps[n]] = hist.get(steps[n], 0) + 1
        shortest = sorted(range(N + 1), key=lambda n: (L[n], n))[:3]
        # largest n for which the word is at least as long as the number itself
        not_smaller = [n for n in range(N + 1) if L[n] >= n]
        e = {"checked_up_to": N, "fixed_points": fixed, "cycles": [list(c) for c in sorted(cycles)], "all_end_at_4": all(x == 4 for x in end),
             "longest_word_up_to_limit": {"n": argmax, "letters": maxlen, "word": zahlwort(argmax, we)},
             "numbers_with_word_at_least_as_long_as_value": not_smaller,
             "max_steps": max(steps), "first_number_with_steps": {str(k): v for k, v in sorted(first_with_steps.items())},
             "steps_histogram_1_to_limit": {str(k): v for k, v in sorted(hist.items())},
             "shortest_words": [[n, zahlwort(n, we)] for n in shortest],
             "example_chain": [[x, zahlwort(x, we)] for x in chain(first_with_steps[max(steps)], we)],
             "letters_first_400": L[:400]}
        # bound for the proof beyond the checked range: longest three-digit group and scale words
        g3 = max(len(below_1000(g, False, we)) for g in range(1, 1000)); sc = max(len(p) for _, p in BIG)
        e["bound"] = {"longest_three_digit_group": g3, "longest_scale_word": sc, "groups_up_to_10^24": 8, "letters_at_most": 8 * (g3 + sc),
                      "argument": "any number below 10^24 has at most 8 groups of three digits; each contributes at most longest_three_digit_group + longest_scale_word letters; so after one step every number is below the checked limit"}
        res["conventions"][conv] = e
        print(conv, "| fixed", fixed, "| cycles", e["cycles"], "| all→4", e["all_end_at_4"], "| max steps", e["max_steps"], e["first_number_with_steps"], "| longest", argmax, maxlen, "| L>=n:", not_smaller, "| bound", e["bound"]["letters_at_most"])
        print("  hist", e["steps_histogram_1_to_limit"]); print("  chain", e["example_chain"]); print("  shortest", e["shortest_words"])
    json.dump(res, open("results.json", "w"), indent=1, ensure_ascii=False)
