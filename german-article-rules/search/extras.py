"""Add to results.json: greedy baseline, reliability of the classic textbook endings, per-rule statistics for the tool."""
import json, collections
from fit import load, classify, accuracy, build, fit, MAXLEN, ART
nouns = load(); R = json.load(open("results.json", encoding="utf-8"))
freq = [n for n in nouns if n[2] >= 3.0]
# ---- greedy baseline: repeatedly add the ending (with its best article) that raises accuracy the most
def greedy(pop, minsup, kmax):
    cnt = collections.Counter()
    for l, g, _ in pop:
        w = l.lower()
        for L in range(1, min(MAXLEN, len(w)) + 1): cnt[w[-L:]] += 1
    cands = [s for s, c in cnt.items() if c >= minsup]
    by_suffix = collections.defaultdict(list)
    for i, (l, g, _) in enumerate(pop):
        w = l.lower()
        for L in range(1, min(MAXLEN, len(w)) + 1):
            if cnt[w[-L:]] >= minsup: by_suffix[w[-L:]].append(i)
    default = max("mfn", key=lambda x: sum(1 for _, g, _ in pop if x in g))
    cur_len = [0] * len(pop); cur_lab = [default] * len(pop); rules = {}; out = {}
    correct = sum(1 for i, (l, g, _) in enumerate(pop) if cur_lab[i] in g); out[0] = correct
    for k in range(1, kmax + 1):
        best = (0, None, None)
        for s in cands:
            if s in rules: continue
            aff = [i for i in by_suffix[s] if cur_len[i] < len(s)]
            if not aff: continue
            base = sum(1 for i in aff if cur_lab[i] in pop[i][1])
            for x in "mfn":
                gain = sum(1 for i in aff if x in pop[i][1]) - base
                if gain > best[0]: best = (gain, s, x)
        if best[1] is None: break
        gain, s, x = best; rules[s] = x; correct += gain
        for i in by_suffix[s]:
            if cur_len[i] < len(s): cur_len[i] = len(s); cur_lab[i] = x
        out[k] = correct
    return out, rules, default
g_all, g_rules, g_def = greedy(nouns, 10, 100)
R["greedy_baseline"] = {"set": "all", "description": "add one ending at a time, always the one that raises the hit rate most (longest ending wins)",
                        "by_k": {str(k): {"correct": v, "accuracy": v / len(nouns)} for k, v in g_all.items() if k in (1, 2, 3, 5, 10, 20, 30, 50, 75, 100)}}
for k in (5, 10, 20, 50, 100): print("k", k, "greedy %.2f%%" % (100 * g_all[k] / len(nouns)), "optimal %.2f%%" % (100 * R["sets"]["all"]["by_k"][str(k)]["accuracy"]))
# ---- classic endings: how reliable is each one on its own?
CLASSIC = [("ung", "f"), ("heit", "f"), ("keit", "f"), ("schaft", "f"), ("ion", "f"), ("tät", "f"), ("ik", "f"), ("ie", "f"), ("ei", "f"), ("ur", "f"), ("enz", "f"), ("anz", "f"), ("in", "f"), ("e", "f"),
           ("chen", "n"), ("lein", "n"), ("ment", "n"), ("um", "n"), ("tum", "n"), ("nis", "n"), ("ma", "n"), ("o", "n"),
           ("ling", "m"), ("ismus", "m"), ("ist", "m"), ("ant", "m"), ("or", "m"), ("ig", "m"), ("ich", "m"), ("er", "m"), ("el", "m"), ("en", "m")]
def stats(pop, s, x):
    hit = [(l, g, z) for l, g, z in pop if l.lower().endswith(s) and len(l) > len(s)]
    ok = [h for h in hit if x in h[1]]
    return len(hit), len(ok)
R["classic_endings"] = []
for s, x in CLASSIC:
    n, ok = stats(nouns, s, x); nf, okf = stats(freq, s, x)
    exc = [l for l, g, z in nouns if l.lower().endswith(s) and len(l) > len(s) and x not in g][:6]
    R["classic_endings"].append({"ending": s, "article": ART[x], "nouns": n, "share": ok / n, "nouns_frequent": nf, "share_frequent": okf / nf if nf else None, "common_exceptions": exc})
    print(f"-{s:7s} {ART[x]}  all {n:6d} {100*ok/n:5.1f}%   frequent {nf:5d} {100*okf/nf:5.1f}%  e.g. {exc[:4]}")
rules = {s: x for s, x in CLASSIC}
dflt = "m"
R["classic_list"] = {"endings": len(CLASSIC), "default": "der", "accuracy_all": accuracy(nouns, rules, dflt) / len(nouns), "accuracy_frequent": accuracy(freq, rules, dflt) / len(freq),
                     "note": "32 endings found in most textbook lists, compiled by us; applied with the same longest-ending-wins logic and default 'der'"}
print("classic list (%d endings): all %.2f%%, frequent %.2f%% | optimal 30: %.2f%%" % (len(CLASSIC), 100 * R["classic_list"]["accuracy_all"], 100 * R["classic_list"]["accuracy_frequent"], 100 * R["sets"]["all"]["by_k"]["30"]["accuracy"]))
# ---- per-rule statistics for the tool (k = 100, fitted on all nouns)
for kk in ("20", "100"):
    e = R["sets"]["all"]["by_k"][kk]; rl = dict((s, x) for s, x in e["rules"]); per = {}
    for l, g, z in nouns:
        a, s = classify(l, rl, e["default"])
        d = per.setdefault(s, {"n": 0, "ok": 0, "ex": [], "exc": []})
        d["n"] += 1
        if a in g:
            d["ok"] += 1
            if len(d["ex"]) < 3: d["ex"].append(l)
        elif len(d["exc"]) < 4: d["exc"].append(ART[g[0]] + " " + l)
    R["sets"]["all"]["by_k"][kk]["per_rule"] = {s: per.get(s, {"n": 0, "ok": 0, "ex": [], "exc": []}) for s in list(rl) + [""]}
json.dump(R, open("results.json", "w"), indent=1, ensure_ascii=False)
