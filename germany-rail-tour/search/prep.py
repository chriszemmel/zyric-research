"""Build the connection list for one service day D (plus D-1 after midnight and D+1) from GTFS.

A connection is one train moving from one stop to the next stop of its trip. Times are seconds
from 00:00 of day D. Only connections between two stops in Germany are kept (riding through a
foreign section is not possible, because those connections are missing). A node is a station:
the parent_station of a stop, or the stop itself.

Output (text, one record per line):
  N <node_index> <state 0..16 (0 = abroad)> <capital 0..16> <name>
  C <dep> <arr> <from_node> <to_node> <trip_index> <board_ok> <alight_ok> <from_counts> <to_counts>
board_ok: passengers may board at from (pickup_type != 1); alight_ok: may alight at to (drop_off_type != 1).
from_counts / to_counts: the stop is a regular passenger stop (pickup 0 or drop-off 0), so a train
stopping there counts as a stop in that state.
Usage: python prep.py FEED_DIR[,FEED_DIR] stops_states.json YYYY-MM-DD out.txt [route_filter]
"""
import csv, datetime as dt, json, sys
from collections import defaultdict


def secs(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + int(s)


def active_services(feed, day):
    wd = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"][day.weekday()]
    ds = day.strftime("%Y%m%d"); act = set()
    for r in csv.DictReader(open(feed + "/calendar.txt", encoding="utf-8-sig")):
        if r["start_date"] <= ds <= r["end_date"] and r[wd] == "1": act.add(r["service_id"])
    for r in csv.DictReader(open(feed + "/calendar_dates.txt", encoding="utf-8-sig")):
        if r["date"] == ds:
            (act.add if r["exception_type"] == "1" else act.discard)(r["service_id"])
    return act


AHEAD = 1
RULE = None

def main(feeds, states_json, date, out):
    S = json.load(open(states_json, encoding="utf-8"))
    D = dt.date.fromisoformat(date)
    node_of = {sid: (v["parent"] or sid) for sid, v in S.items()}
    nodes = {}; info = {}
    def node(sid):
        n = node_of[sid]
        if n not in nodes:
            nodes[n] = len(nodes)
            v = S.get(n, S[sid])
            st = 0 if v["state"] == "abroad" else int(v["state"])
            cap = int(v["capital"]) if v["capital"] else 0
            info[n] = (st, cap, v["name"])
        return nodes[n]
    conns = []; trips = {}
    for feed in feeds.split(","):
        days = [(D + dt.timedelta(days=k), 86400 * k) for k in range(-1, AHEAD + 1)]
        act = {off: active_services(feed, d) for d, off in days}
        trip_service = {r["trip_id"]: r["service_id"] for r in csv.DictReader(open(feed + "/trips.txt", encoding="utf-8-sig"))}
        if RULE:
            agn = {r["agency_id"]: r["agency_name"] for r in csv.DictReader(open(feed + "/agency.txt", encoding="utf-8-sig"))}
            pref = lambda n: "".join(ch for ch in (n.split(" ")[0] if n else "") if ch.isalpha())
            ok_route = {r["route_id"] for r in csv.DictReader(open(feed + "/routes.txt", encoding="utf-8-sig"))
                        if pref(r["route_short_name"]) in RULE["allowed_prefixes"] and agn.get(r["agency_id"]) not in RULE["excluded_agencies"]}
            trip_route = {r["trip_id"]: r["route_id"] for r in csv.DictReader(open(feed + "/trips.txt", encoding="utf-8-sig"))}
            trip_service = {t: s for t, s in trip_service.items() if trip_route[t] in ok_route}
        rows = defaultdict(list)
        for r in csv.DictReader(open(feed + "/stop_times.txt", encoding="utf-8-sig")):
            rows[r["trip_id"]].append(r)
        for tid, st in rows.items():
            st.sort(key=lambda r: int(r["stop_sequence"]))
            sv = trip_service.get(tid)
            for _, off in days:
                if sv not in act[off]: continue
                key = (feed, tid, off)
                for a, b in zip(st, st[1:]):
                    dep = secs(a["departure_time"]) + off; arr = secs(b["arrival_time"]) + off
                    if arr < -3600 or dep > (AHEAD + 1) * 86400 + 6 * 3600: continue
                    if off == -86400 and dep < 0: continue          # yesterday's trips only after midnight
                    sa, sb = S[a["stop_id"]]["state"], S[b["stop_id"]]["state"]
                    if sa == "abroad" or sb == "abroad": continue
                    if key not in trips: trips[key] = len(trips)
                    pa, da = a["pickup_type"] or "0", a["drop_off_type"] or "0"
                    pb, db = b["pickup_type"] or "0", b["drop_off_type"] or "0"
                    conns.append((dep, arr, node(a["stop_id"]), node(b["stop_id"]), trips[key],
                                  int(pa != "1"), int(db != "1"), int(pa == "0" or da == "0"), int(pb == "0" or db == "0")))
    conns.sort()
    with open(out, "w", encoding="utf-8") as f:
        for n, i in sorted(nodes.items(), key=lambda x: x[1]):
            st, cap, name = info[n]
            f.write(f"N {i} {st} {cap} {name}\n")
        for c in conns:
            f.write("C " + " ".join(map(str, c)) + "\n")
    with open(out + ".trips.tsv", "w", encoding="utf-8") as f:
        for (feed, tid, off), i in sorted(trips.items(), key=lambda x: x[1]):
            f.write(f"{i}\t{feed}\t{tid}\t{(D + dt.timedelta(days=off // 86400)).isoformat()}\n")
    with open(out + ".nodes.tsv", "w", encoding="utf-8") as f:
        for n, i in sorted(nodes.items(), key=lambda x: x[1]):
            f.write(f"{i}\t{n}\n")
    print(date, "nodes", len(nodes), "connections", len(conns), "trips", len(trips))


if __name__ == "__main__":
    if len(sys.argv) > 5: AHEAD = int(sys.argv[5])
    if len(sys.argv) > 6: RULE = json.load(open(sys.argv[6], encoding="utf-8"))
    main(*sys.argv[1:5])
