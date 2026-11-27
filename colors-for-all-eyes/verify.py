"""Independent checker (does NOT import cvdlib/colorspacious).
Implements Petroff (2021) Eq. 1 with the colour-science package:
  dE_cvd = min over colour pairs, over {normal, deutan_s, protan_s, tritan_s}, s = 1..100,
  of the Euclidean distance in CAM02-UCS.
Also checks the lightness constraints of Petroff's group 2:
  J' in [Jlo, Jhi]  and  |J'_i - J'_j| >= dJ for all pairs.
usage: python3 -I verify.py palette.json   (json: {"hex": [...], "constraints": [Jlo, Jhi, dJ]})
"""
import json, sys, itertools, warnings
import numpy as np
warnings.filterwarnings("ignore")
import colour

RGB_CS = colour.RGB_COLOURSPACES["sRGB"]
XYZ_W = np.array([0.95047, 1.0, 1.08883])      # D65, 2 deg, colour domain-1 scale (Y=1)
L_A = 64 / np.pi / 5                              # sRGB reference viewing conditions
Y_B = 20.0
SURROUND = colour.VIEWING_CONDITIONS_CIECAM02["Average"]
KIND = {"deutan": "Deuteranomaly", "protan": "Protanomaly", "tritan": "Tritanomaly"}

def hex_to_linear(h):
    h = h.lstrip("#")
    v = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return colour.cctf_decoding(v, function="sRGB")

def ucs(lin_rgb):
    XYZ = colour.RGB_to_XYZ(lin_rgb, RGB_CS, apply_cctf_decoding=False)
    return colour.XYZ_to_CAM02UCS(XYZ, XYZ_w=XYZ_W, L_A=L_A, Y_b=Y_B, surround=SURROUND)

def check(hexes, constraints=None):
    lin = np.array([hex_to_linear(h) for h in hexes])
    worst = (np.inf, None)
    views = {"normal": [ucs(lin)]}
    for name, kind in KIND.items():
        views[name] = []
        for s in range(1, 101):
            M = colour.matrix_cvd_Machado2009(kind, s / 100)
            views[name].append((s, ucs(lin @ M.T)))
    for i, j in itertools.combinations(range(len(hexes)), 2):
        d = np.linalg.norm(views["normal"][0][i] - views["normal"][0][j])
        if d < worst[0]: worst = (d, (hexes[i], hexes[j], "normal", None))
        for name in KIND:
            for s, U in views[name]:
                d = np.linalg.norm(U[i] - U[j])
                if d < worst[0]: worst = (d, (hexes[i], hexes[j], name, s))
    J = views["normal"][0][:, 0]
    out = {"n": len(hexes), "dE_cvd": round(float(worst[0]), 3), "worst": worst[1],
           "J_range": [round(float(J.min()), 2), round(float(J.max()), 2)],
           "dJ_min": round(float(np.min(np.diff(np.sort(J)))), 3)}
    if constraints:
        lo, hi, dj = constraints
        out["constraints_ok"] = bool(J.min() >= lo - 1e-9 and J.max() <= hi + 1e-9 and out["dJ_min"] >= dj - 1e-9)
    return out

if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    print(json.dumps(check(data["hex"], data.get("constraints")), indent=1))
