"""Optimal ending rules for der/die/das.

A rule list is a set of endings, each with an article, plus a default article. A noun gets the
article of the LONGEST ending in the list that it ends with (default if none). For every k this
program finds the list of k endings that classifies the most nouns correctly, exactly, by dynamic
programming over the tree of endings (a chosen ending overrides its shorter parents).
Candidate endings: 1 to 6 final letters, shared by at least MINSUP nouns of the fitting set.
Usage: python fit.py  ->  results.json"""
import json, sys, random
import numpy as np
MAXLEN, K = 6, 300
G = "mfn"; ART = {"m": "der", "f": "die", "n": "das"}

def load(fn="nouns.tsv"):
    out = []
    for line in open(fn, encoding="utf-8"):
        lemma, g, z, gen = line.rstrip("\n").split("\t")
        out.append((lemma, g, float(z)))
    return out

class Node:
    __slots__ = ("suffix", "children", "res", "A", "C", "size")
    def __init__(self, suffix): self.suffix = suffix; self.children = []; self.res = np.zeros(3, dtype=np.int64)

def build(nouns, minsup):
    """Tree of candidate endings. res = nouns ending with this ending that are not inside a candidate child."""
    from collections import defaultdict
    groups = defaultdict(list)
    def rec(suffix, items):
        node = Node(suffix)
        by = defaultdict(list)
        d = len(suffix)
        for w, g in items:
            if len(w) > d and d < MAXLEN: by[w[-d - 1]].append((w, g))
            else:
                for x in g: node.res["mfn".index(x)] += 1
        for ch, sub in sorted(by.items()):
            if len(sub) >= minsup: node.children.append(rec(ch + suffix, sub))
            else:
                for w, g in sub:
                    for x in g: node.res["mfn".index(x)] += 1
        return node
    return rec("", [(l.lower(), g) for l, g, _ in nouns])

def maxplus(a, b, cap):
    n = min(len(a) + len(b) - 1, cap + 1)
    out = np.full(n, -1, dtype=np.int64)
    if len(a) > len(b): a, b = b, a
    for i in range(len(a)):
        m = min(len(b), n - i)
        if m <= 0: break
        np.maximum(out[i:i + m], a[i] + b[:m], out=out[i:i + m])
    return out

def solve(node, cap=K):
    """node.A[lab] = best number of correct nouns in the subtree with at most k chosen endings,
    when the nearest chosen ending above predicts lab."""
    for c in node.children: solve(c, cap)
    C = []
    for x in range(3):
        acc = np.zeros(1, dtype=np.int64)
        for c in node.children: acc = maxplus(acc, c.A[x], cap)
        C.append(acc)
    node.C = C
    n = min(max(len(c) for c in C) + 1, cap + 1)
    sel = np.full(n, -1, dtype=np.int64)
    for x in range(3):
        s = node.res[x] + C[x]
        m = min(len(s), n - 1)
        np.maximum(sel[1:1 + m], s[:m], out=sel[1:1 + m])
    A = []
    for lab in range(3):
        f = np.full(n, -1, dtype=np.int64)
        f[:len(C[lab])] = node.res[lab] + C[lab][:n]
        a = np.maximum(f, sel)
        A.append(np.maximum.accumulate(a))
    node.A = A

def extract(node, k, lab, out, is_root=False, cap=K):
    """Recover one optimal rule list. lab = inherited label (None at the root = must choose default)."""
    def val(arr, i): return arr[min(i, len(arr) - 1)] if i >= 0 else -1
    if is_root:
        x = max(range(3), key=lambda x: node.res[x] + val(node.C[x], k)); out["default"] = G[x]; budget = k
    else:
        notsel = node.res[lab] + val(node.C[lab], k)
        best_x = max(range(3), key=lambda x: (node.res[x] + val(node.C[x], k - 1)) if k >= 1 else -1)
        selv = node.res[best_x] + val(node.C[best_x], k - 1) if k >= 1 else -1
        if selv > notsel: x = best_x; out["rules"].append((node.suffix, G[x])); budget = k - 1
        else: x = lab; budget = k
    # split the budget among the children: redo the max-plus chain and walk it backwards
    pref = [np.zeros(1, dtype=np.int64)]
    for c in node.children: pref.append(maxplus(pref[-1], c.A[x], cap))
    b = min(budget, len(pref[-1]) - 1)
    target = pref[-1][b]
    for i in range(len(node.children) - 1, -1, -1):
        c = node.children[i]
        for kc in range(0, min(b, len(c.A[x]) - 1) + 1):
            if b - kc < len(pref[i]) and pref[i][b - kc] + c.A[x][kc] == target:
                extract(c, kc, x, out, cap=cap); b -= kc; target = pref[i][b]; break
        else: raise RuntimeError("split not found")

def classify(word, rules, default):
    w = word.lower()
    for L in range(min(MAXLEN, len(w)), 0, -1):
        if w[-L:] in rules: return rules[w[-L:]], w[-L:]
    return default, ""

def accuracy(nouns, rules, default):
    return sum(1 for l, g, _ in nouns if classify(l, rules, default)[0] in g)

def fit(nouns, minsup, ks):
    root = build(nouns, minsup); solve(root)
    res = {}
    def count(n): return 1 + sum(count(c) for c in n.children)
    ncand = count(root) - 1
    for k in ks:
        out = {"rules": []}; extract(root, k, None, out, is_root=True)
        rules = dict(out["rules"]); correct = accuracy(nouns, rules, out["default"])
        best = int(max(root.res[x] + root.C[x][min(k, len(root.C[x]) - 1)] for x in range(3)))
        assert correct == best, (k, correct, best)
        res[k] = {"default": out["default"], "rules": sorted(rules.items(), key=lambda r: (len(r[0]), r[0])), "correct": correct, "n": len(nouns)}
    return res, ncand, root

if __name__ == "__main__":
    nouns = load()
    KS = [0, 1, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200, 300]
    freq = [n for n in nouns if n[2] >= 3.0]
    out = {"experiment": "german-gender-rules", "max_ending_length": MAXLEN, "sets": {}}
    for name, pop, minsup in (("all", nouns, 10), ("frequent", freq, 5)):
        res, ncand, root = fit(pop, minsup, KS)
        out["sets"][name] = {"n_nouns": len(pop), "min_support": minsup, "candidate_endings": ncand, "by_k": {}}
        for k in KS:
            r = res[k]; rules = dict(r["rules"])
            other = nouns if name == "frequent" else freq
            out["sets"][name]["by_k"][str(k)] = {"default": r["default"], "rules": r["rules"], "correct": r["correct"], "accuracy": r["correct"] / r["n"],
                                                 "accuracy_on_other_set": accuracy(other, rules, r["default"]) / len(other)}
            print(name, "k=%3d" % k, "acc %.2f%%" % (100 * r["correct"] / r["n"]), "| on other set %.2f%%" % (100 * out["sets"][name]["by_k"][str(k)]["accuracy_on_other_set"]),
                  "default", r["default"], [f"-{s}:{ART[g]}" for s, g in r["rules"]][:14] if k <= 15 else "", flush=True)
    # generalisation: fit on a random half, test on the other half (5 seeds)
    gen = {}
    for seed in range(5):
        rnd = random.Random(seed); idx = list(range(len(nouns))); rnd.shuffle(idx)
        A = [nouns[i] for i in idx[::2]]; B = [nouns[i] for i in idx[1::2]]
        res, _, _ = fit(A, 5, KS)
        for k in KS:
            rules = dict(res[k]["rules"])
            gen.setdefault(str(k), []).append([res[k]["correct"] / len(A), accuracy(B, rules, res[k]["default"]) / len(B)])
    out["split_half"] = {k: {"train": sum(a for a, b in v) / len(v), "test": sum(b for a, b in v) / len(v), "runs": v} for k, v in gen.items()}
    for k in KS: print("split-half k=%3d train %.2f%% test %.2f%%" % (k, 100 * out["split_half"][str(k)]["train"], 100 * out["split_half"][str(k)]["test"]))
    json.dump(out, open("results.json", "w"), indent=1, ensure_ascii=False)
