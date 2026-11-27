"""Shared metric (search side): Petroff 2021 Eq. 1 using colorspacious.

dE_cvd(c1,c2) = min over {normal, deutan_s, protan_s, tritan_s} of CAM02-UCS distance,
s in severities. Uses colorspacious defaults (sRGB, D65, CIECAM02 standard viewing).
"""
import numpy as np
from colorspacious import cspace_convert

TYPES = ["deuteranomaly", "protanomaly", "tritanomaly"]

def to_ucs(rgb01):
    return cspace_convert(rgb01, "sRGB1", "CAM02-UCS")

def to_ucs_cvd(rgb01, cvd_type, severity):
    sim = cspace_convert(rgb01, {"name": "sRGB1+CVD", "cvd_type": cvd_type,
                                 "severity": severity}, "sRGB1")
    return cspace_convert(sim, "sRGB1", "CAM02-UCS")

def views(rgb01, severity=100):
    """Return array (4, n, 3): normal + 3 CVD simulations in CAM02-UCS."""
    out = [to_ucs(rgb01)]
    for t in TYPES:
        out.append(to_ucs_cvd(rgb01, t, severity))
    return np.stack(out)

def min_pair_dist(rgb01, severities=(100,)):
    """Min over pairs, conditions, severities. Returns (value, (i,j,cond,sev))."""
    rgb01 = np.asarray(rgb01, float)
    n = len(rgb01)
    best = (np.inf, None)
    iu = np.triu_indices(n, 1)
    for s in severities:
        V = views(rgb01, s)
        for c in range(4):
            if s != severities[0] and c == 0:
                continue  # normal vision independent of severity
            D = np.linalg.norm(V[c][:, None, :] - V[c][None, :, :], axis=-1)[iu]
            k = int(np.argmin(D))
            if D[k] < best[0]:
                best = (float(D[k]), (int(iu[0][k]), int(iu[1][k]), c, s))
    return best

def hex2rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)]) / 255.0

def rgb2hex(r):
    r = np.clip(np.round(np.asarray(r) * 255), 0, 255).astype(int)
    return '#%02X%02X%02X' % tuple(r)
