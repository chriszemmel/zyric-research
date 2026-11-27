"""Baselines, real-text measurement and collision report for the shortcut tables.

1. Greedy baseline (same rules and weights): words by frequency, each takes its best free code.
2. Real text: every character of the corpus counts as one keystroke (letters, digits, punctuation,
   spaces; Shift is not counted). A simulated typist uses every shortcut in the table.
     saved      = keystrokes not typed thanks to shortcuts
     misfire    = a token of the text that equals a code and would be expanded against the writer's
                  will (e.g. the abbreviation 'ad' turning into 'and'). Word boundaries are all
                  non-letters, including apostrophes and hyphens (the conservative choice).
   Reported: saving as a share of ALL keystrokes, misfires per 10,000 words, the worst offenders.
Usage: python evaluate.py <corpus_dir>"""
import json, sys, re, collections
from model import load, edges, KAPPA
import corpora

WORD = re.compile(r"[^\W\d_]+", re.UNICODE)

def greedy(words, E, n):
    by_word = {}
    for (w, c), wt in E.items(): by_word.setdefault(w, []).append((wt, c))
    used = set(); pairs = []; total = 0
    for w in words:
        if len(pairs) == n: break
        opts = [(wt, c) for wt, c in by_word.get(w, []) if c not in used]
        if not opts: continue
        wt, c = max(opts); used.add(c); pairs.append((w, c)); total += wt
    return pairs, total

def measure(text, pairs):
    code_of = {w: c for w, c in pairs}; word_of = {c: w for w, c in pairs}
    total_keys = len(text); n_words = 0; saved = 0; used = 0
    misfires = collections.Counter(); caps_misfires = 0
    for m in WORD.finditer(text):
        tok = m.group(0); low = tok.lower(); n_words += 1
        if low in code_of:
            saved += len(tok) - len(code_of[low]); used += 1
        elif low in word_of:
            misfires[low] += 1
            if tok.isupper(): caps_misfires += 1
    nm = sum(misfires.values())
    return {"characters": total_keys, "words": n_words, "shortcut_uses": used, "saved_keystrokes": saved,
            "saving_share_of_all_keystrokes": saved / total_keys,
            "misfires": nm, "misfires_per_10k_words": 1e4 * nm / n_words, "misfires_in_capitals": caps_misfires,
            "net_saving_share_if_misfire_costs_10": (saved - KAPPA * nm) / total_keys,
            "worst_misfires": [[c, word_of[c], k] for c, k in misfires.most_common(8)]}

if __name__ == "__main__":
    texts = corpora.load(sys.argv[1])
    out = {"corpora": {l: {k: {"characters": len(v), "words": len(WORD.findall(v))} for k, v in texts[l].items()} for l in texts}, "tables": {}}
    for lang in ("de", "en"):
        F = load(lang)
        for variant, lengths in (("safe", (2, 3)), ("short", (1, 2, 3))):
            R = json.load(open(f"result_{lang}_{variant}.json", encoding="utf-8"))
            words, E = edges(F, lengths); denom = R["keystrokes_per_100M_words"]
            rows = []
            for n in (25, 50, 100, 200, 300, 500, 1000, 2000):
                tab = R["tables"][str(n)]; pairs = [tuple(p) for p in tab["pairs"]]
                gp, gw = greedy(words, E, n)
                gsaved = sum(F[w] * (len(w) - len(c)) for w, c in gp)
                row = {"n": n, "optimal_weight": tab["weight"], "greedy_weight": gw,
                       "optimal_saving_rate": tab["saving_rate"], "greedy_saving_rate": gsaved / denom,
                       "optimal_net_rate": tab["net_saving_rate"],
                       "greedy_net_rate": (gsaved - KAPPA * sum(F.get(c, 0) for _, c in gp)) / denom,
                       "real_text": {}, "real_text_greedy": {}}
                for name, text in texts[lang].items():
                    row["real_text"][name] = measure(text, pairs)
                    g = measure(text, gp)
                    row["real_text_greedy"][name] = {k: g[k] for k in ("saving_share_of_all_keystrokes", "misfires_per_10k_words", "net_saving_share_if_misfire_costs_10")}
                rows.append(row)
                if n in (100, 500):
                    print(f"\n{lang} {variant} n={n}: model {100*row['optimal_saving_rate']:.2f}% (greedy {100*row['greedy_saving_rate']:.2f}%)")
                    for name, r in row["real_text"].items():
                        g = row["real_text_greedy"][name]
                        print(f"   {name[:38]:38s} {r['words']:>8} words  saved {100*r['saving_share_of_all_keystrokes']:5.2f}% (greedy {100*g['saving_share_of_all_keystrokes']:5.2f}%)  misfires/10k {r['misfires_per_10k_words']:5.1f}  net {100*r['net_saving_share_if_misfire_costs_10']:5.2f}%  worst {r['worst_misfires'][:4]}")
            out["tables"][f"{lang}_{variant}"] = rows
    json.dump(out, open("evaluation.json", "w"), indent=1, ensure_ascii=False)
