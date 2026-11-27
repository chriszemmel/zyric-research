"""Turn a search result (search/tour output) into a plan with GTFS ids, for publication and for verify.py.
Usage: python make_plan.py result.json connections.txt FEED_DIR rule trains min_transfer_s name date out.json
"""
import csv, datetime as dt, json, sys

def hms(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + int(s)

def main(res, conn, feed, rule, trains, T, name, date, out):
    R = json.load(open(res, encoding="utf-8"))
    need = set()
    for L in R["legs"]: need |= {L["board_conn"], L["alight_conn"]}
    conns = {}; k = -1
    with open(conn, encoding="utf-8") as f:
        for line in f:
            if line[0] != "C": continue
            k += 1
            if k in need:
                d, a, u, v, trip, *_ = line.split()[1:]; conns[k] = (int(d), int(a), int(u), int(v), int(trip))
    trips = {}
    for line in open(conn + ".trips.tsv", encoding="utf-8"):
        i, fd, tid, sd = line.rstrip("\n").split("\t"); trips[int(i)] = (tid, sd)
    nodes = {}
    for line in open(conn + ".nodes.tsv", encoding="utf-8"):
        i, n = line.rstrip("\n").split("\t"); nodes[int(i)] = n
    stops = {r["stop_id"]: r for r in csv.DictReader(open(feed + "/stops.txt", encoding="utf-8-sig"))}
    want = {trips[conns[L["board_conn"]][4]][0] for L in R["legs"]}
    st = {}
    for r in csv.DictReader(open(feed + "/stop_times.txt", encoding="utf-8-sig")):
        if r["trip_id"] in want: st.setdefault(r["trip_id"], []).append(r)
    D = dt.date.fromisoformat(date); legs = []
    for L in R["legs"]:
        bd, _, bu, _, trip = conns[L["board_conn"]]; _, aa, _, av, _ = conns[L["alight_conn"]]
        tid, sd = trips[trip]; off = (dt.date.fromisoformat(sd) - D).days * 86400
        station = lambda s: stops[s].get("parent_station") or s
        rows = st[tid]
        fr = next(r for r in rows if station(r["stop_id"]) == nodes[bu] and hms(r["departure_time"]) == bd - off)
        to = next(r for r in rows if station(r["stop_id"]) == nodes[av] and hms(r["arrival_time"]) == aa - off)
        legs.append({"trip_id": tid, "service_date": sd, "from_stop_id": fr["stop_id"], "from": stops[fr["stop_id"]]["stop_name"],
                     "dep_s": hms(fr["departure_time"]), "to_stop_id": to["stop_id"], "to": stops[to["stop_id"]]["stop_name"],
                     "arr_s": hms(to["arrival_time"])})
    plan = {"name": name, "date": date, "rule": rule, "trains": trains, "min_transfer_s": int(T), "duration_s": R["best_s"],
            "search": {k: R[k] for k in ("mode", "transfer_s", "cap_s", "labels", "pushes", "boardings", "seconds")}, "legs": legs}
    json.dump(plan, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(name, R["best_s"], len(legs), "legs")

if __name__ == "__main__":
    main(*sys.argv[1:10])
