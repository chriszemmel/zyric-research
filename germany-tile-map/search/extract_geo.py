"""Extract centroids and land-border adjacency for the admin-1 units of a country
from Natural Earth 10m admin-1 (public domain). Self-contained."""
import json, sys, math
from shapely.geometry import shape
from shapely.ops import unary_union
src, iso, out = sys.argv[1], sys.argv[2], sys.argv[3]
fc = json.load(open(src, encoding="utf-8"))
units = {}
for f in fc["features"]:
    p = f["properties"]
    if p.get("iso_a2") != iso: continue
    code = p.get("iso_3166_2") or p.get("code_hasc")
    g = shape(f["geometry"]).buffer(0)
    if code in units: units[code] = (units[code][0], unary_union([units[code][1], g]))
    else: units[code] = (p.get("name"), g)
codes = sorted(units)
lat0 = sum(units[c][1].centroid.y for c in codes) / len(codes)
kx = 111.32 * math.cos(math.radians(lat0)); ky = 110.57
res = {"source": "Natural Earth 10m admin-1 states/provinces (public domain), nvkelso/natural-earth-vector",
       "country": iso, "units": {}, "adjacent": [], "border_km": {}}
for c in codes:
    name, g = units[c]
    ce = g.centroid
    res["units"][c] = {"name": name, "lon": round(ce.x, 4), "lat": round(ce.y, 4),
                       "x_km": round((ce.x) * kx, 1), "y_km": round(ce.y * ky, 1),
                       "area_km2": round(g.area * kx * ky)}
for i, a in enumerate(codes):
    for b in codes[i + 1:]:
        ga, gb = units[a][1], units[b][1]
        if ga.distance(gb) > 1e-6: continue
        inter = ga.boundary.intersection(gb.buffer(1e-4))
        L = inter.length
        km = L * (kx + ky) / 2
        if km > 1.0:
            res["adjacent"].append([a, b]); res["border_km"][a + "|" + b] = round(km, 1)
json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
print(iso, len(codes), "units", len(res["adjacent"]), "adjacent pairs")
for c in codes: print(c, res["units"][c])
print(res["border_km"])
