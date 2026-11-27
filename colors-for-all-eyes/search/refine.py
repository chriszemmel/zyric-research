"""8-bit coordinate ascent on a coarse palette. Objective = Petroff dE_cvd over
severities SEV (dense near 100), under group-2 lightness constraints.
usage: python3 refine.py coarse.json out.json
"""
import sys, json, itertools, numpy as np, warnings
warnings.filterwarnings("ignore")
from cvdlib import to_ucs, to_ucs_cvd, TYPES, hex2rgb, rgb2hex, min_pair_dist

SEV = list(range(100, 0, -5))
data = json.load(open(sys.argv[1]))
JLO, JHI, DJ = data["constraints"]
P = np.array([np.round(hex2rgb(h) * 255) for h in data["hex"]], int)
N = len(P)

def views_all(rgb255):
    x = np.asarray(rgb255, float) / 255
    out = [to_ucs(x)]
    for t in TYPES:
        for s in SEV:
            out.append(to_ucs_cvd(x, t, s))
    return np.stack(out)          # (1+3*len(SEV), n, 3)

def pmin(Va, Vb):
    return np.linalg.norm(Va[:, :, None, :] - Vb[:, None, :, :], axis=-1).min(0)   # (na, nb)

V = views_all(P)
def score():
    D = pmin(V, V); np.fill_diagonal(D, np.inf); return D.min()

f = score(); print("start", round(f, 3))
offs = np.array(list(itertools.product(range(-4, 5), repeat=3)))
for radius_pass in range(40):
    improved = False
    for a in range(N):
        rest = [k for k in range(N) if k != a]
        Vr = V[:, rest]
        Dr = pmin(Vr, Vr); np.fill_diagonal(Dr, np.inf); f_rest = Dr.min()
        C = np.clip(P[a] + offs, 0, 255); C = np.unique(C, axis=0)
        Vc = views_all(C)
        J = Vc[0, :, 0]; Jr = V[0, rest, 0]
        feas = (J >= JLO) & (J <= JHI) & np.all(np.abs(J[:, None] - Jr[None, :]) >= DJ, 1)
        m = pmin(Vc, Vr).min(1); m[~feas] = -1
        x = int(np.argmax(m)); newf = min(f_rest, m[x])
        if newf > f + 1e-4:
            P[a] = C[x]; V[:, a] = Vc[:, x]; f = newf; improved = True
    print("pass", radius_pass, round(f, 3), flush=True)
    if not improved:
        break

hexes = [rgb2hex(p / 255) for p in P]
full = min_pair_dist(P / 255, tuple(range(1, 101)))
out = {"N": N, "constraints": [JLO, JHI, DJ], "hex": hexes,
       "dE_cvd_sev1_100": round(full[0], 3), "worst": full[1]}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out))
