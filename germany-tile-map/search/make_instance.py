import json, sys
from metrics import MARGIN_KM
geo = json.load(open(sys.argv[1])); codes = sorted(geo["units"]); n = len(codes)
adj = {tuple(sorted(e)) for e in geo["adjacent"]}
print(n)
for a in codes: print(" ".join("1" if tuple(sorted((a, b))) in adj else "0" for b in codes))
def sgn(d): return 1 if d > MARGIN_KM else (-1 if d < -MARGIN_KM else 0)
for a in codes: print(" ".join(str(sgn(geo["units"][a]["y_km"] - geo["units"][b]["y_km"])) if a != b else "0" for b in codes))
for a in codes: print(" ".join(str(sgn(geo["units"][a]["x_km"] - geo["units"][b]["x_km"])) if a != b else "0" for b in codes))
