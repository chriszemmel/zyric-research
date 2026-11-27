"""Check the video's planned legs against one day of the GTFS feed: does a train of that line leave
that station at that time (and reach the target), on the given date?"""
import csv, sys, datetime as dt
from collections import defaultdict
feed, date = sys.argv[1], sys.argv[2]
LEGS = [("RE1","Homburg","05:05","Ludwigshafen"),("S1","Ludwigshafen","06:21","Osterburken"),("RE8","Osterburken",None,"Würzburg"),
        ("RE54","Würzburg","09:37","Bamberg"),("RE29","Bamberg","10:56","Erfurt"),("RB59","Erfurt","12:09","Sangerhausen"),
        ("RE8","Sangerhausen",None,"Halle"),("S5","Halle","14:01","Leipzig Messe"),("RE13","Leipzig",None,"Roßlau"),
        ("RE7","Roßlau","15:10","Friedrichstr"),("S1","Friedrichstr",None,"Oranienburg"),("RE85","Oranienburg","17:39","Schwerin"),
        ("RE1","Schwerin","21:09","Hamburg"),("RB41","Hamburg","23:36","Bremen"),("RE8","Bremen","02:08","Wunstorf"),("S1","Wunstorf","04:28","Minden")]
D = dt.date.fromisoformat(date); wd = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
def active(day):
    ds = day.strftime("%Y%m%d"); a = set()
    for r in csv.DictReader(open(feed+"/calendar.txt", encoding="utf-8-sig")):
        if r["start_date"] <= ds <= r["end_date"] and r[wd[day.weekday()]] == "1": a.add(r["service_id"])
    for r in csv.DictReader(open(feed+"/calendar_dates.txt", encoding="utf-8-sig")):
        if r["date"] == ds: (a.add if r["exception_type"] == "1" else a.discard)(r["service_id"])
    return a
act = active(D) | active(D + dt.timedelta(days=1))
routes = {r["route_id"]: r["route_short_name"] for r in csv.DictReader(open(feed+"/routes.txt", encoding="utf-8-sig"))}
trips = {r["trip_id"]: routes[r["route_id"]] for r in csv.DictReader(open(feed+"/trips.txt", encoding="utf-8-sig")) if r["service_id"] in act}
stops = {r["stop_id"]: r["stop_name"] for r in csv.DictReader(open(feed+"/stops.txt", encoding="utf-8-sig"))}
seq = defaultdict(list)
for r in csv.DictReader(open(feed+"/stop_times.txt", encoding="utf-8-sig")):
    if r["trip_id"] in trips: seq[r["trip_id"]].append(r)
for line, fr, dep, to in LEGS:
    hits = []
    for tid, rows in seq.items():
        if trips[tid] != line: continue
        rows.sort(key=lambda r: int(r["stop_sequence"]))
        for k, r in enumerate(rows):
            if fr.lower() in stops[r["stop_id"]].lower() and (dep is None or r["departure_time"][:5] in (dep, "%02d:%s" % (int(dep[:2]) + 24, dep[3:]))):
                if any(to.lower() in stops[x["stop_id"]].lower() for x in rows[k+1:]):
                    hits.append(r["departure_time"][:5])
    print(f"{line:5s} {fr} {dep or '(any)'} -> {to}: {'found ' + ', '.join(sorted(set(hits))[:4]) if hits else 'NOT in the timetable'}")
