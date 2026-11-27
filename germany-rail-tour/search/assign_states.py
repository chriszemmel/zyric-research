"""Assign every GTFS stop to a German state (VG250, GF=4) or 'abroad'; flag stops near a state border
and stops inside the 16 capital municipalities. Usage: python assign_states.py GTFS_DIR VG250.gpkg out.json"""
import csv, json, sqlite3, struct, sys
from shapely import wkb
from shapely.geometry import Point
from shapely.strtree import STRtree
from pyproj import Transformer

CAPITALS = {"01": "Kiel", "02": "Hamburg", "03": "Hannover", "04": "Bremen", "05": "Düsseldorf", "06": "Wiesbaden",
            "07": "Mainz", "08": "Stuttgart", "09": "München", "10": "Saarbrücken", "11": "Berlin", "12": "Potsdam",
            "13": "Schwerin", "14": "Dresden", "15": "Magdeburg", "16": "Erfurt"}

def gpkg_geom(blob):
    flags = blob[3]; env = (flags >> 1) & 7
    n = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[env]
    return wkb.loads(bytes(blob[8 + n:]))

def main(gdir, gpkg, out):
    c = sqlite3.connect(gpkg)
    lan = [(r[0], r[1], gpkg_geom(r[2])) for r in c.execute("select SN_L, GEN, geom from vg250_lan where GF=4")]
    gem = [(r[0], r[1], gpkg_geom(r[2])) for r in c.execute("select SN_L, GEN, geom from vg250_gem where GF=4")]
    caps = {}
    for sn, gen, g in gem:
        if CAPITALS.get(sn) == gen or (sn == "02" and gen == "Hamburg") or (sn == "11" and gen == "Berlin"):
            caps[sn] = caps[sn].union(g) if sn in caps else g
    assert len(caps) == 16, sorted(caps)
    tr = Transformer.from_crs("EPSG:4326", "EPSG:25832", always_xy=True)
    tree = STRtree([g for _, _, g in lan])
    borders = [g.boundary for _, _, g in lan]
    stops = {}
    for f in gdir.split(","):
        for r in csv.DictReader(open(f + "/stops.txt", encoding="utf-8-sig")):
            stops[r["stop_id"]] = r
    res = {}
    for sid, r in stops.items():
        x, y = tr.transform(float(r["stop_lon"]), float(r["stop_lat"]))
        p = Point(x, y)
        hit = [i for i in tree.query(p) if lan[i][2].contains(p)]
        state = lan[hit[0]][0] if hit else "abroad"
        dmin = min(b.distance(p) for b in borders) if True else None
        cap = state if state in caps and caps[state].contains(p) else None
        res[sid] = {"name": r["stop_name"], "state": state, "border_m": round(dmin), "capital": cap,
                    "parent": r.get("parent_station") or ""}
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    from collections import Counter
    print("stops", len(res), Counter(v["state"] for v in res.values()).most_common())
    near = sorted((v["border_m"], v["name"], v["state"]) for v in res.values() if v["border_m"] < 1000 and v["state"] != "abroad")
    print("stops within 1 km of a state or national border:", len(near))
    print("capital stops per state:", Counter(v["capital"] for v in res.values() if v["capital"]))

if __name__ == "__main__":
    main(*sys.argv[1:])
