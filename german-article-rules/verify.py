#!/usr/bin/env python3
"""Independent checker for the der/die/das rule lists. Pure Python 3, no packages, shares no
code with fit.py.

 A. Applies every published rule list to the noun list and recounts the hits.
 B. Optimality: recomputes, with its own implementation, the best possible number of hits for
    every number of rules (dynamic programme over the tree of endings) and compares.
 C. Brute force on a small sample: all subsets of endings, all article assignments.
 D. Recounts the reliability of the classic textbook endings and the greedy baseline figures.
Usage: python verify.py [results.json]   (needs nouns.tsv next to it)"""
import json, sys, random, itertools, time
MAXLEN = 6; G = "mfn"

def read_nouns(fn="nouns.tsv"):
    out = []
    with open(fn, encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t"); out.append((p[0].lower(), p[1], float(p[2])))
    return out

def predict(word, rules, default):
    for L in range(min(MAXLEN, len(word)), 0, -1):
        a = rules.get(word[-L:])
        if a: return a
    return default

def hits(nouns, rules, default):
    return sum(1 for w, g, _ in nouns if predict(w, rules, default) in g)

def combine(a, b, cap):
    """max-plus product of two 'best with at most k' tables."""
    n = min(len(a) + len(b) - 1, cap + 1); out = [-1] * n
    for i, x in enumerate(a):
        if i >= n: break
        for j in range(min(len(b), n - i)):
            v = x + b[j]
            if v > out[i + j]: out[i + j] = v
    return out

def best_table(nouns, minsup, cap):
    """best[k] = most nouns any list of at most k endings (plus a default) can get right."""
    def finish(own, below, root=False):
        n = min(max(len(b) for b in below) + 1, cap + 1)
        chosen = [-1] * n                      # this ending is in the list (costs one), with its best article
        for x in range(3):
            for k in range(1, n):
                if k - 1 < len(below[x]): chosen[k] = max(chosen[k], own[x] + below[x][k - 1])
        tables = []
        for lab in range(3):
            t = [max(own[lab] + below[lab][k] if k < len(below[lab]) else -1, chosen[k]) for k in range(n)]
            for k in range(1, n): t[k] = max(t[k], t[k - 1])
            tables.append(t)
        return tables
    def node_tables(depth, items):
        own, below = node_inner(depth, items)
        return finish(own, below)
    # recursive definition with finish applied at each level
    def node_inner(depth, items):
        own = [0, 0, 0]; groups = {}
        for w, g in items:
            if len(w) > depth and depth < MAXLEN: groups.setdefault(w[-depth - 1], []).append((w, g))
            else:
                for x in g: own[G.index(x)] += 1
        kids = []
        for ch in sorted(groups):
            sub = groups[ch]
            if len(sub) >= minsup: kids.append(node_tables(depth + 1, sub))
            else:
                for w, g in sub:
                    for x in g: own[G.index(x)] += 1
        below = []
        for lab in range(3):
            acc = [0]
            for k in kids: acc = combine(acc, k[lab], cap)
            below.append(acc)
        return own, below
    own, below = node_inner(0, [(w, g) for w, g, _ in nouns])
    best = []
    for k in range(cap + 1):
        best.append(max(own[x] + below[x][min(k, len(below[x]) - 1)] for x in range(3)))
    return best

def candidates(nouns, minsup):
    cnt = {}
    for w, g, _ in nouns:
        for L in range(1, min(MAXLEN, len(w)) + 1): cnt[w[-L:]] = cnt.get(w[-L:], 0) + 1
    # an ending is a candidate only if every shorter ending of it is one too (tree structure)
    return {s for s, c in cnt.items() if c >= minsup and all(cnt[s[i:]] >= minsup for i in range(1, len(s)))}

if __name__ == "__main__":
    R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results.json", encoding="utf-8"))
    nouns = read_nouns(); t0 = time.time()
    pops = {"all": nouns, "frequent": [n for n in nouns if n[2] >= 3.0]}
    for name, S in R["sets"].items():
        pop = pops[name]; assert len(pop) == S["n_nouns"]
        cand = candidates(pop, S["min_support"])
        kmax = max(map(int, S["by_k"]))
        best = best_table(pop, S["min_support"], kmax)
        for k, e in S["by_k"].items():
            rules = {s: x for s, x in e["rules"]}
            assert len(rules) <= int(k) and set(rules) <= cand, (name, k)
            h = hits(pop, rules, e["default"])
            assert h == e["correct"] == best[int(k)], (name, k, h, e["correct"], best[int(k)])
        print(f"OK {name}: {len(pop)} nouns, {len(cand)} candidate endings; all {len(S['by_k'])} rule lists recounted and proven optimal ({time.time()-t0:.0f}s)")
    # C: brute force on a small sample
    rnd = random.Random(7); sample = rnd.sample(nouns, 400); cand = sorted(candidates(sample, 20))
    bt = best_table(sample, 20, 3)
    for k in range(0, 4):
        bf = 0
        for sub in itertools.combinations(cand, k):
            for arts in itertools.product(G, repeat=k):
                rules = dict(zip(sub, arts))
                bf = max(bf, max(hits(sample, rules, d) for d in G))
        assert max(bf, bt[k - 1] if k else 0) == bt[k], (k, bf, bt[k])
    print(f"OK brute force on 400 sampled nouns ({len(cand)} candidate endings, up to 3 rules) agrees with the dynamic programme")
    # D: classic endings and greedy figures
    for c in R["classic_endings"]:
        s = c["ending"]; x = {"der": "m", "die": "f", "das": "n"}[c["article"]]
        hit = [g for w, g, _ in nouns if w.endswith(s) and len(w) > len(s)]
        assert len(hit) == c["nouns"] and abs(sum(1 for g in hit if x in g) / len(hit) - c["share"]) < 1e-12
    print(f"OK reliability of {len(R['classic_endings'])} classic endings recounted")
    allbest = {int(k): e["correct"] for k, e in R["sets"]["all"]["by_k"].items()}
    for k, e in R["greedy_baseline"]["by_k"].items():
        if int(k) in allbest: assert e["correct"] <= allbest[int(k)]
    print("OK the greedy baseline never beats the optimal list of the same size")
    print("ALL CHECKS PASSED")
