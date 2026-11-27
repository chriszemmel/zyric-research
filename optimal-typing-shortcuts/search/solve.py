"""Optimal shortcut tables by successive shortest augmenting paths (min-cost flow).
One run yields the optimal table for EVERY size N = 1..NMAX, plus an exact integer dual
certificate (u, v, lam) for selected sizes, which verify.py checks without trusting this file.
Usage: python solve.py <lang> <variant>     variant: safe (codes of 2-3 letters) | short (1-3 letters)"""
import sys, json, heapq, time
from model import load, edges, K, KAPPA, VOCAB

def solve(words, E, nmax, snapshots):
    codes = sorted({c for _, c in E})
    wi = {w: i for i, w in enumerate(words)}; ci = {c: i for i, c in enumerate(codes)}
    W, C = len(words), len(codes)
    adj = [[] for _ in range(W)]
    for (w, c), wt in E.items(): adj[wi[w]].append((ci[c], wt))
    # potentials: reduced cost of word->code = -wt + pw - pc >= 0 ; S->word = pS - pw >= 0 ; code->T = pc - pT >= 0
    pw = [max((wt for _, wt in a), default=0) for a in adj]
    pc = [0] * C; pT = 0; pS = max(pw)
    mw = [-1] * W; mc = [-1] * C            # matching
    wt_of = {}
    for i, a in enumerate(adj):
        for j, wt in a: wt_of[i, j] = wt
    order = sorted(range(W), key=lambda i: -pw[i])
    total = 0; curve = []; snaps = {}
    INF = float("inf")
    for step in range(1, nmax + 1):
        # Dijkstra from S on reduced costs, stop when T is settled
        dw = {}; dc = {}; prev_c = {}; prev_w = {}
        heap = []
        for i in range(W):
            if mw[i] < 0:
                d = pS - pw[i]; dw[i] = d; heap.append((d, 0, i))
        heapq.heapify(heap)
        donew = set(); donec = set(); best_t = INF; best_code = -1
        while heap:
            d, kind, x = heapq.heappop(heap)
            if d >= best_t: break
            if kind == 0:
                if x in donew or d > dw.get(x, INF): continue
                donew.add(x)
                for j, wt in adj[x]:
                    if mw[x] == j: continue
                    nd = d - wt + pw[x] - pc[j]
                    if nd < dc.get(j, INF):
                        dc[j] = nd; prev_c[j] = x; heapq.heappush(heap, (nd, 1, j))
            else:
                if x in donec or d > dc.get(x, INF): continue
                donec.add(x)
                if mc[x] < 0:
                    nd = d + pc[x] - pT
                    if nd < best_t: best_t = nd; best_code = x
                else:
                    i = mc[x]
                    nd = d + wt_of[i, x] + pc[x] - pw[i]      # backward arc code->word
                    if nd < dw.get(i, INF):
                        dw[i] = nd; prev_w[i] = x; heapq.heappush(heap, (nd, 0, i))
        if best_code < 0: break
        path_gain = (pS - pT) - best_t      # = minus (true cost of the path)
        if path_gain <= 0: break
        # update potentials of settled nodes
        for i in donew: pw[i] += dw[i] - best_t
        for j in donec: pc[j] += dc[j] - best_t
        pS -= best_t
        # augment
        j = best_code
        while True:
            i = prev_c[j]; old = mw[i]
            mw[i] = j; mc[j] = i
            if old < 0: break          # word i was free: path started here
            j = old                    # word i was reached through its old code; re-match that code
        total += path_gain
        curve.append(total)
        if step in snapshots:
            lam = pS - pT
            u = {words[i]: pw[i] - (pS) for i in range(W) if mw[i] >= 0}
            v = {codes[j]: pT - pc[j] for j in range(C) if mc[j] >= 0}
            snaps[step] = {"pairs": sorted(((words[i], codes[mw[i]]) for i in range(W) if mw[i] >= 0),
                                           key=lambda p: -E[p]),
                           "lam": lam, "u": u, "v": v, "weight": total}
    return curve, snaps

if __name__ == "__main__":
    lang, variant = sys.argv[1], sys.argv[2]
    lengths = (2, 3) if variant == "safe" else (1, 2, 3)
    F = load(lang); words, E = edges(F, lengths)
    snapshots = [25, 50, 100, 200, 300, 500, 1000, 2000]
    t0 = time.time()
    curve, snaps = solve(words, E, max(snapshots), set(snapshots))
    print(lang, variant, "steps", len(curve), "time", round(time.time() - t0), flush=True)
    denom = sum(f * (len(w) + 1) for w, f in F.items())
    out = {"lang": lang, "variant": variant, "code_lengths": lengths, "kappa": KAPPA, "K": K, "vocab": VOCAB,
           "keystrokes_per_100M_words": denom, "tables": {}}
    for n, s in snaps.items():
        saved = sum(F[w] * (len(w) - len(c)) for w, c in s["pairs"])
        pen = sum(KAPPA * F.get(c, 0) for w, c in s["pairs"])
        assert sum(E[p] for p in s["pairs"]) == s["weight"], "weight mismatch"
        out["tables"][str(n)] = {"n": n, "pairs": s["pairs"], "weight": s["weight"], "saved_keystrokes": saved,
                                  "penalty_keystrokes": pen, "saving_rate": saved / denom,
                                  "net_saving_rate": (saved - pen) / denom,
                                  "certificate": {"lam": s["lam"], "u": s["u"], "v": s["v"]}}
        print(n, f"saving {100*saved/denom:.2f}%  net {100*(saved-pen)/denom:.2f}%", s["pairs"][:12], flush=True)
    out["curve_weight"] = curve
    tiny_words = words[:7]
    tiny_E = {p: w for p, w in E.items() if p[0] in tiny_words}
    tc, ts = solve(tiny_words, tiny_E, 3, {3})
    out["selftest"] = {"words": tiny_words, "n": 3, "weight": tc[min(3, len(tc)) - 1]}
    json.dump(out, open(f"result_{lang}_{variant}.json", "w"), ensure_ascii=False)
