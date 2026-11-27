#!/usr/bin/env python3
"""Independent checker for published rail-tour plans. Pure Python 3, no packages, shares no code with
the search (search/prep.py, search/tour.cpp, search/make_plan.py).

For every plan it checks against the raw GTFS feed and the official state boundaries (VG250):
  1. every train runs on the stated date (calendar.txt + calendar_dates.txt);
  2. it calls at the boarding stop at the stated departure time with boarding allowed, and later at the
     alighting stop at the stated arrival time with alighting allowed;
  3. every stop it calls at between boarding and alighting lies in Germany (Deutschlandticket area);
  4. it is a regional train from the regional feed (or any train for the all-trains variant);
  5. each change is inside one station (same stop or same parent station) with at least the stated
     minimum transfer time, and the chain of legs is in time order;
  6. the visited set covers all 16 targets under the stated rule:
       alight  - the start stop and every alighting stop count (regular stops only),
       stop    - additionally every regular stop the train calls at while you are on board,
       capital - like "stop", but the target is the capital municipality;
  7. the duration is the first departure to the last arrival.
State and capital of a stop are computed here from VG250 with an own UTM projection and an own
point-in-polygon test (ray casting).

Usage: python verify.py plans.json GTFS_DIR[,GTFS_DIR] DE_VG250.gpkg ticket_rule.json
"""
import csv, json, math, sqlite3, struct, sys
from collections import defaultdict

# ---------------------------------------------------------------- geometry (VG250, EPSG:25832)
def utm32(lat, lon):
    """WGS84/ETRS89 -> UTM zone 32N (Krueger series, sub-metre)."""
    a = 6378137.0; f = 1 / 298.257222101; k0 = 0.9996; lon0 = math.radians(9)
    n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64)
    al = [n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240]
    phi = math.radians(lat); lam = math.radians(lon) - lon0
    e = math.sqrt(f * (2 - f))
    t = math.sinh(math.atanh(math.sin(phi)) - e * math.atanh(e * math.sin(phi)))
    xi = math.atan2(t, math.cos(lam)); eta = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    x = eta + sum(al[j] * math.cos(2 * (j + 1) * xi) * math.sinh(2 * (j + 1) * eta) for j in range(3))
    y = xi + sum(al[j] * math.sin(2 * (j + 1) * xi) * math.cosh(2 * (j + 1) * eta) for j in range(3))
    return 500000 + k0 * A * x, k0 * A * y


def parse_wkb(b, o=0):
    """Returns (list of polygons as lists of rings, new offset). Handles Polygon and MultiPolygon."""
    end = "<" if b[o] == 1 else ">"; o += 1
    typ = struct.unpack_from(end + "I", b, o)[0] % 1000; o += 4
    if typ == 3:
        nr = struct.unpack_from(end + "I", b, o)[0]; o += 4; rings = []
        for _ in range(nr):
            npt = struct.unpack_from(end + "I", b, o)[0]; o += 4
            pts = struct.unpack_from(end + "%dd" % (2 * npt), b, o); o += 16 * npt
            rings.append(list(zip(pts[0::2], pts[1::2])))
        return [rings], o
    if typ == 6:
        npoly = struct.unpack_from(end + "I", b, o)[0]; o += 4; out = []
        for _ in range(npoly):
            p, o = parse_wkb(b, o); out += p
        return out, o
    raise ValueError(typ)


def gpkg_polys(blob):
    flags = blob[3]; env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(flags >> 1) & 7]
    return parse_wkb(bytes(blob), 8 + env)[0]


def inside(x, y, polys):
    for rings in polys:
        cnt = 0
        for ring in rings:
            for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
                if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): cnt += 1
        if cnt % 2: return True
    return False


class Areas:
    CAPS = {"01": "Kiel", "02": "Hamburg", "03": "Hannover", "04": "Bremen", "05": "Düsseldorf", "06": "Wiesbaden",
            "07": "Mainz", "08": "Stuttgart", "09": "München", "10": "Saarbrücken", "11": "Berlin", "12": "Potsdam",
            "13": "Schwerin", "14": "Dresden", "15": "Magdeburg", "16": "Erfurt"}

    def __init__(self, gpkg):
        c = sqlite3.connect(gpkg)
        self.states = [(sn, gpkg_polys(g)) for sn, g in c.execute("select SN_L, geom from vg250_lan where GF=4")]
        self.caps = [(sn, gpkg_polys(g)) for sn, gen, g in c.execute("select SN_L, GEN, geom from vg250_gem where GF=4")
                     if self.CAPS.get(sn) == gen]
        self.cache = {}

    def of(self, lat, lon):
        k = (lat, lon)
        if k not in self.cache:
            x, y = utm32(lat, lon)
            st = next((sn for sn, p in self.states if inside(x, y, p)), None)
            cp = next((sn for sn, p in self.caps if inside(x, y, p)), None)
            self.cache[k] = (st, cp)
        return self.cache[k]

# ---------------------------------------------------------------- timetable
def hms(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + int(s)


class Feed:
    def __init__(self, dirs):
        self.routes = {}; self.stops = {}; self.trips = {}; self.cal = {}; self.cdates = defaultdict(dict); self.st = defaultdict(list); self.feed_of = {}
        for d in dirs.split(","):
            for r in csv.DictReader(open(d + "/stops.txt", encoding="utf-8-sig")): self.stops[r["stop_id"]] = r
            for r in csv.DictReader(open(d + "/trips.txt", encoding="utf-8-sig")): self.trips[r["trip_id"]] = r; self.feed_of[r["trip_id"]] = d
            ag = {r["agency_id"]: r["agency_name"] for r in csv.DictReader(open(d + "/agency.txt", encoding="utf-8-sig"))}
            for r in csv.DictReader(open(d + "/routes.txt", encoding="utf-8-sig")):
                self.routes[r["route_id"]] = (r["route_short_name"], ag.get(r["agency_id"], ""))
            for r in csv.DictReader(open(d + "/calendar.txt", encoding="utf-8-sig")): self.cal[r["service_id"]] = r
            for r in csv.DictReader(open(d + "/calendar_dates.txt", encoding="utf-8-sig")): self.cdates[r["service_id"]][r["date"]] = r["exception_type"]
        self.want = set()

    def load_stop_times(self, trip_ids, dirs):
        self.want = set(trip_ids)
        for d in dirs.split(","):
            for r in csv.DictReader(open(d + "/stop_times.txt", encoding="utf-8-sig")):
                if r["trip_id"] in self.want: self.st[r["trip_id"]].append(r)
        for v in self.st.values(): v.sort(key=lambda r: int(r["stop_sequence"]))

    def runs(self, trip_id, date):  # date YYYY-MM-DD
        import datetime as dt
        sid = self.trips[trip_id]["service_id"]; ds = date.replace("-", "")
        ex = self.cdates[sid].get(ds)
        if ex == "1": return True
        if ex == "2": return False
        c = self.cal.get(sid)
        if not c or not (c["start_date"] <= ds <= c["end_date"]): return False
        wd = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"][dt.date.fromisoformat(date).weekday()]
        return c[wd] == "1"

    def station(self, stop_id):
        return self.stops[stop_id].get("parent_station") or stop_id


def check(plan, F, A):
    import datetime as dt
    errs = []; rule = plan["rule"]; T = plan["min_transfer_s"]; base = dt.date.fromisoformat(plan["date"])
    def abs_t(date, sec): return (dt.date.fromisoformat(date) - base).days * 86400 + sec
    visited = set(); key = lambda stop: A.of(float(F.stops[stop]["stop_lat"]), float(F.stops[stop]["stop_lon"]))
    def target(stop):
        st, cp = key(stop)
        return cp if rule == "capital" else st
    prev = None; t_first = t_last = None
    for i, L in enumerate(plan["legs"]):
        tid = L["trip_id"]
        if tid not in F.trips: errs.append(f"leg {i}: unknown trip {tid}"); continue
        if not F.runs(tid, L["service_date"]): errs.append(f"leg {i}: trip {tid} does not run on {L['service_date']}")
        if plan["trains"] == "regional":
            line, op = F.routes[F.trips[tid]["route_id"]]
            prefix = "".join(ch for ch in (line.split(" ")[0] if line else "") if ch.isalpha())
            if "rv" not in F.feed_of[tid].split("/")[-1]: errs.append(f"leg {i}: not a regional-feed trip")
            if prefix not in TICKET["allowed_prefixes"] or op in TICKET["excluded_agencies"]:
                errs.append(f"leg {i}: {line} ({op}) is not covered by the Deutschlandticket rule")
        rows = F.st[tid]; idx = {r["stop_id"]: k for k, r in enumerate(rows)}
        a = next((k for k, r in enumerate(rows) if r["stop_id"] == L["from_stop_id"] and hms(r["departure_time"]) == L["dep_s"]), None)
        b = next((k for k, r in enumerate(rows) if r["stop_id"] == L["to_stop_id"] and hms(r["arrival_time"]) == L["arr_s"]), None)
        if a is None or b is None or a >= b: errs.append(f"leg {i}: stops/times not found in trip {tid}"); continue
        if (rows[a]["pickup_type"] or "0") == "1": errs.append(f"leg {i}: boarding not allowed at {L['from_stop_id']}")
        if (rows[b]["drop_off_type"] or "0") == "1": errs.append(f"leg {i}: alighting not allowed at {L['to_stop_id']}")
        for r in rows[a:b + 1]:
            if key(r["stop_id"])[0] is None: errs.append(f"leg {i}: passes a stop outside Germany ({F.stops[r['stop_id']]['stop_name']})")
        dep = abs_t(L["service_date"], L["dep_s"]); arr = abs_t(L["service_date"], L["arr_s"])
        if prev is not None:
            p_arr, p_stop = prev
            if F.station(p_stop) != F.station(L["from_stop_id"]): errs.append(f"leg {i}: change between different stations")
            if dep - p_arr < T: errs.append(f"leg {i}: transfer {dep - p_arr}s below {T}s")
        else:
            t_first = dep
            if (rows[a]["pickup_type"] or "0") == "0": visited.add(target(L["from_stop_id"]))
        regular = lambda r: (r["pickup_type"] or "0") == "0" or (r["drop_off_type"] or "0") == "0"
        if rule in ("stop", "capital"):
            for r in rows[a:b + 1]:
                if regular(r): visited.add(target(r["stop_id"]))
        elif regular(rows[b]):
            visited.add(target(rows[b]["stop_id"]))
        prev = (arr, L["to_stop_id"]); t_last = arr
    visited.discard(None)
    if len(visited) != 16: errs.append(f"only {len(visited)} of 16 targets: missing {sorted(set('%02d' % k for k in range(1, 17)) - visited)}")
    dur = (t_last - t_first) if t_first is not None else None
    if dur != plan["duration_s"]: errs.append(f"duration {dur} differs from stated {plan['duration_s']}")
    return errs, dur


TICKET = None

def main():
    global TICKET
    TICKET = json.load(open(sys.argv[4], encoding="utf-8")) if len(sys.argv) > 4 else {"allowed_prefixes": [], "excluded_agencies": []}
    plans = json.load(open(sys.argv[1], encoding="utf-8"))
    F = Feed(sys.argv[2]); F.load_stop_times({L["trip_id"] for p in plans for L in p["legs"]}, sys.argv[2])
    A = Areas(sys.argv[3]); bad = 0
    for p in plans:
        errs, dur = check(p, F, A)
        print(("OK   " if not errs else "FAIL ") + p["name"], f"{dur // 3600}:{dur // 60 % 60:02d}" if dur else "", *errs, sep="\n  " if errs else " ")
        bad += bool(errs)
    print("ALL PLANS PASSED" if not bad else f"{bad} PLAN(S) FAILED")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
