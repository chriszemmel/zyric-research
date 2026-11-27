"""Iterated local search for max-min dE_cvd palettes under Petroff group-2 constraints.
usage: python3 search.py N Jlo Jhi dJ seconds seed
"""
import sys, json, time, numpy as np, warnings
warnings.filterwarnings("ignore")
from cvdlib import views, min_pair_dist, rgb2hex

N = int(sys.argv[1]); JLO, JHI, DJ = map(float, sys.argv[2:5])
BUDGET = float(sys.argv[5]); rng = np.random.default_rng(int(sys.argv[6]))

P = np.load("pool.npz"); rgb = P["rgb"]; V = P["V"]
J = V[0, :, 0]
ok = (J >= JLO) & (J <= JHI)
rgb, V, J = rgb[ok], V[:, ok], J[ok]
M = len(rgb)

def dist_to(idx_list, x=None):
    """min over conditions of distance from every pool colour (or subset x) to each colour in idx_list -> (len, k)"""
    X = V if x is None else V[:, x]
    out = None
    for c in range(V.shape[0]):
        d = np.linalg.norm(X[c][:, None, :] - V[c][idx_list][None, :, :], axis=-1)
        out = d if out is None else np.minimum(out, d)
    return out

def pair_matrix(S):
    D = dist_to(S, S)
    np.fill_diagonal(D, np.inf)
    return D

def score(S):
    D = pair_matrix(S); return D.min(), D

def improve(S):
    S = list(S)
    f, D = score(S)
    while True:
        i, j = np.unravel_index(np.argmin(D), D.shape)
        best = None
        for a in (i, j):
            rest = [s for k, s in enumerate(S) if k != a]
            m = dist_to(rest).min(1)
            feas = np.all(np.abs(J[:, None] - J[rest][None, :]) >= DJ, axis=1)
            m = np.where(feas, m, -1)
            x = int(np.argmax(m))
            Dr = pair_matrix(rest); f_rest = Dr.min()
            newf = min(f_rest, m[x])
            if newf > f + 1e-6 and (best is None or newf > best[0]):
                best = (newf, a, x)
        if best is None:
            return S, f
        S[best[1]] = best[2]
        f, D = score(S)

def random_start():
    for _ in range(1000):
        slack = (JHI - JLO) - (N - 1) * DJ
        offs = np.sort(rng.uniform(0, slack, N))
        targets = JLO + offs + np.arange(N) * DJ
        S = []
        for tJ in targets:
            cand = np.flatnonzero(np.abs(J - tJ) < 0.5)
            cand = [c for c in rng.permutation(cand)[:50] if all(abs(J[c] - J[s]) >= DJ for s in S)]
            if not cand: break
            S.append(int(cand[0]))
        if len(S) == N:
            return S
    raise RuntimeError("no feasible start")

t0 = time.time(); best = (-1, None); hist = []
while time.time() - t0 < BUDGET:
    S, f = improve(random_start())
    # perturbation rounds (iterated local search)
    for _ in range(12):
        T = list(S)
        for a in rng.choice(N, size=2, replace=False):
            for _try in range(200):
                x = int(rng.integers(M))
                if all(abs(J[x] - J[s]) >= DJ for k, s in enumerate(T) if k != a):
                    T[a] = x; break
        T, g = improve(T)
        if g > f:
            S, f = T, g
    hist.append(float(f))
    if f > best[0]:
        best = (float(f), S)
        print(f"{time.time()-t0:6.0f}s  restart {len(hist)}  best {f:.3f}", flush=True)

S = best[1]
out = {"N": N, "constraints": [JLO, JHI, DJ], "dE_pool": best[0],
       "hex": [rgb2hex(rgb[s] / 255) for s in S], "restarts": len(hist)}
json.dump(out, open(f"coarse_{N}_{sys.argv[6]}.json", "w"), indent=1)
print(json.dumps(out))
