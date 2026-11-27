import json, subprocess, sys
from metrics import evaluate, show
geo = json.load(open("geo_DE.json")); codes = sorted(geo["units"]); U = geo["units"]
base = open("inst_DE.txt").read()
def run(R, C, thr, fcap=0):
    def sg(d): return 1 if d > thr else (-1 if d < -thr else 0)
    extra = "\n".join(" ".join(str(sg(U[a]["y_km"] - U[b]["y_km"])) if a != b else "0" for b in codes) for a in codes)
    out = subprocess.run(["./bnb3", str(R), str(C), str(fcap), "200"], input=base + extra + "\n", capture_output=True, text=True, timeout=600).stdout
    res = json.loads(out)
    if res["best"] < 0: print(f"{R}x{C}, strict above {thr} km: no layout possible  (nodes {res['nodes']})"); return
    grids = [{codes[i]: divmod(c, C) for i, c in enumerate(s)} for s in res["solutions"]]
    ev = sorted(((evaluate(g, geo)["ties"], json.dumps(g, sort_keys=True), g) for g in grids))
    g = ev[0][2]; e = evaluate(g, geo)
    print(f"{R}x{C}, strict above {thr} km: error {res['best']/2}, flips {e['flips']}, ties {e['ties']}, optima {res['count']}, nodes {res['nodes']}, {res['seconds']}s | edge {e['neighbours_edge']} corner {e['neighbours_corner']} lost {e['neighbours_lost']} false edge {e['false_edge']} false corner {e['false_corner']}")
    print(show(g)); 
    json.dump({"canvas": [R, C], "threshold_km": thr, "error_half_points": res["best"], "grid": {k: list(v) for k, v in g.items()}}, open(f"strict_{R}x{C}_{thr}.json", "w"))
for R, C, thr in [(5, 5, 100), (5, 5, 120), (5, 5, 150), (6, 5, 100), (6, 4, 100), (7, 4, 100), (6, 5, 150)]:
    run(R, C, thr)
