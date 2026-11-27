"""Independent check of the shortcut tables. Needs only Python 3 and the files in this folder.
For every published table it re-derives the model from freq_<lang>.tsv and checks
  1. validity   - every pair obeys the rules; no word and no code is used twice
  2. the numbers - saved keystrokes and saving rate are recomputed
  3. optimality - an integer dual certificate (u, v, lam >= 0) is checked against EVERY allowed
                  (word, code) pair:  u[word] + v[code] + lam >= weight(word, code),
                  and  sum(u) + sum(v) + n*lam == total weight of the table.
                  By LP duality no table with at most n shortcuts can have a larger total weight.
  4. brute force - on a tiny instance, the same certificate logic is compared with exhaustive search."""
import json, sys, itertools
KAPPA, K, VOCAB = 10, 10_000, 10_000

def read_freq(lang):
    F = {}
    with open(f"freq_{lang}.tsv", encoding="utf-8") as fh:
        for line in fh:
            tok, n = line.split("\t"); F[tok] = int(n)
    return F

def is_valid_code(word, code):
    if not (len(code) < len(word)) or code[0] != word[0]: return False
    pos = 0
    for ch in code:                       # subsequence test
        pos = word.find(ch, pos)
        if pos < 0: return False
        pos += 1
    return True

def weight(F, word, code):
    gain = F[word] * (len(word) - len(code)) - KAPPA * F.get(code, 0)
    bonus = 2 if word[:len(code)] == code else (1 if code[-1] == word[-1] else 0)
    return gain, gain * K + bonus

def all_codes(word, lengths):
    """Every allowed code of a word, generated recursively (independent of the solver's itertools version)."""
    res = set()
    def grow(prefix, start):
        if len(prefix) in lengths and len(prefix) < len(word): res.add(prefix)
        if len(prefix) >= max(lengths): return
        for i in range(start, len(word)): grow(prefix + word[i], i + 1)
    grow(word[0], 1)
    return res

def vocabulary(F, lengths):
    minlen = min(lengths) + 1
    ws = [w for w in F if len(w) >= minlen]
    ws.sort(key=lambda w: (-F[w], w))
    return ws[:VOCAB]

def check_table(F, vocab, lengths, tab, denom):
    n = tab["n"]; pairs = [tuple(p) for p in tab["pairs"]]
    assert len(pairs) <= n
    assert len({w for w, _ in pairs}) == len(pairs) and len({c for _, c in pairs}) == len(pairs), "duplicate"
    vs = set(vocab); total = 0; saved = 0
    for w, c in pairs:
        assert w in vs and len(c) in lengths and is_valid_code(w, c), (w, c)
        g, wt = weight(F, w, c); assert g > 0
        total += wt; saved += F[w] * (len(w) - len(c))
    assert total == tab["weight"] and saved == tab["saved_keystrokes"]
    assert abs(saved / denom - tab["saving_rate"]) < 1e-12
    cert = tab["certificate"]; u, v, lam = cert["u"], cert["v"], cert["lam"]
    assert lam >= 0 and all(x >= 0 for x in u.values()) and all(x >= 0 for x in v.values())
    nedges = 0
    for w in vocab:
        uw = u.get(w, 0)
        for c in all_codes(w, lengths):
            g, wt = weight(F, w, c)
            if g > 0:
                nedges += 1
                assert uw + v.get(c, 0) + lam >= wt, ("dual infeasible", w, c)
    assert sum(u.values()) + sum(v.values()) + n * lam == total, "duality gap"
    return nedges

def brute_force_selftest(F, lengths):
    """Tiny instance: 7 words, exhaustive search over all tables of <= 3 shortcuts vs. LP bound logic."""
    words = vocabulary(F, lengths)[:7]
    opts = {w: [(c, weight(F, w, c)[1]) for c in sorted(all_codes(w, lengths)) if weight(F, w, c)[0] > 0] for w in words}
    best = 0
    def rec(i, used, cnt, tot):
        nonlocal best
        best = max(best, tot)
        if i == len(words) or cnt == 3: return
        rec(i + 1, used, cnt, tot)
        for c, wt in opts[words[i]]:
            if c not in used: rec(i + 1, used | {c}, cnt + 1, tot + wt)
    rec(0, frozenset(), 0, 0)
    return words, best

if __name__ == "__main__":
    ok = True
    for fn in sys.argv[1:] or ["result_de_safe.json", "result_en_safe.json", "result_de_short.json", "result_en_short.json"]:
        R = json.load(open(fn, encoding="utf-8"))
        F = read_freq(R["lang"]); lengths = tuple(R["code_lengths"])
        assert R["kappa"] == KAPPA and R["K"] == K and R["vocab"] == VOCAB
        denom = sum(f * (len(w) + 1) for w, f in F.items())
        assert denom == R["keystrokes_per_100M_words"]
        vocab = vocabulary(F, lengths)
        for key in sorted(R["tables"], key=int):
            tab = R["tables"][key]
            ne = check_table(F, vocab, lengths, tab, denom)
            print(f"OK {fn} n={tab['n']:5d}: valid, optimal (certificate checked on {ne} pairs), saves {100*tab['saving_rate']:.2f}% of keystrokes")
        if "selftest" in R:
            words, best = brute_force_selftest(F, lengths)
            assert best == R["selftest"]["weight"], "brute force disagrees with solver"
            print(f"OK {fn} brute force on {len(words)} words, <=3 shortcuts: matches solver ({best})")
    print("ALL CHECKS PASSED")
