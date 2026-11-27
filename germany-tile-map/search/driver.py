"""Pareto front (neighbour error, flips) for each canvas via the exhaustive C++ search."""
import json, subprocess, sys, time
from metrics import evaluate, show
geo = json.load(open(sys.argv[1])); inst = sys.argv[2]; codes = sorted(geo["units"])
canvases = [tuple(map(int, a.split("x"))) for a in sys.argv[3:]]
out = {}
proven = []
TLIM = 300
CAPS = [0, 1, 2, 3, 4, 6]
for R, C in canvases:
    front = []; prev = None
    for fcap in CAPS:
        t0 = time.time()
        ub = 80 if prev is None else prev - 1          # only strict improvements are of interest
        try:
            res = json.loads(subprocess.run(["./bnb2", str(R), str(C), str(fcap), str(ub)], stdin=open(inst), capture_output=True, text=True, timeout=TLIM).stdout)
        except subprocess.TimeoutExpired:
            print(f"{R}x{C} flips<={fcap}: not finished within {TLIM}s - front above this cap is NOT proven", flush=True)
            out.setdefault("unfinished", []).append([R, C, fcap]); break
        if res["best"] < 0:
            print(f"{R}x{C} flips<={fcap}: no layout with error <= {ub/2} (nodes {res['nodes']}, {time.time()-t0:.1f}s)", flush=True)
            proven.append({"canvas": [R, C], "flip_cap": fcap, "no_layout_with_error_at_most_half_points": ub, "nodes": res["nodes"], "seconds": res["seconds"]}); continue
        prev = res["best"]
        grids = [{codes[i]: list(divmod(cell, C)) for i, cell in enumerate(s)} for s in res["solutions"]]
        ev = [(evaluate(g, geo), g) for g in grids]
        fmin = min(e["flips"] for e, g in ev)
        ev = [(e, g) for e, g in ev if e["flips"] == fmin]
        tmin = min(e["ties"] for e, g in ev)
        best = sorted([(e, g) for e, g in ev if e["ties"] == tmin], key=lambda x: json.dumps(x[1], sort_keys=True))
        e, g = best[0]
        assert e["error_half_points"] == res["best"] and e["connected"]
        print(f"{R}x{C} flips<={fcap}: error={res['best']/2} flips={fmin} ties={tmin}  #optimal={res['count']} (#min-ties {len(best)}) nodes={res['nodes']} {time.time()-t0:.1f}s")
        print(show(g), flush=True)
        front.append({"canvas": [R, C], "flip_cap": fcap, "error_half_points": res["best"], "flips": fmin, "ties": tmin,
                      "n_optimal_layouts": res["count"], "n_optimal_min_ties": len(best), "nodes": res["nodes"], "seconds": res["seconds"],
                      "grid": g, "all_min_tie_grids": [x[1] for x in best][:20], "detail": {k: v for k, v in e.items() if k != "flip_list"}})
    out[f"{R}x{C}"] = front
out["no_improvement_proofs"] = proven
json.dump(out, open(f"front_{geo['country']}.json", "w"), indent=1)
