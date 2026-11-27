# Germany rail tour: the fastest scheduled journey through all 16 states on regional trains

**Category: new record, on paper.** The question is how fast you can pass through all 16 German states using only regional trains (the trains covered by the Deutschlandticket). It is solved exactly from the published timetable for three dates of the 2026 timetable year. The best plan takes **23 h 17 min** (Saturday 5 December 2026, at least 3 minutes for every change). That is 36 minutes less than the 23:53 scheduled time of the best plan found from the same timetable year, and the plan also meets that plan's rules.

**This is a plan according to the scheduled timetable, not a journey that was travelled. Delays, cancellations and construction notices after the data date are not included.**

Web page (English and German): <https://zyric.de/research/germany-rail-tour>

## Result

Saturday 5 December 2026, start 16:12 in Petershagen-Lahde (North Rhine-Westphalia), arrival Sunday 15:29 in Homburg (Saar) (Saarland), 20 trains, 23 h 17 min:

| train | from | dep | to | arr | new state |
|---|---|---|---|---|---|
| RE78 | Petershagen-Lahde | 16:12 | Nienburg (Weser) | 16:49 | Lower Saxony |
| RE8 | Nienburg (Weser) | 16:54 | Bremen Hbf | 17:39 | Bremen |
| RB41 | Bremen Hbf | 17:57 | Hamburg-Harburg | 19:13 | Hamburg |
| S3 | Hamburg-Harburg | 19:19 | Hamburg Hbf | 19:35 | |
| S7 | Hamburg Hbf | 19:44 | Reinbek | 20:09 | Schleswig-Holstein |
| S7 | Reinbek | 20:14 | Hamburg-Bergedorf | 20:17 | |
| RE1 | Hamburg-Bergedorf | 20:33 | Schwerin Hbf | 21:51 | Mecklenburg-Western Pomerania |
| RE8 | Schwerin Hbf | 21:54 | Wittenberge | 22:54 | Brandenburg |
| RE8 | Wittenberge | 23:05 | Berlin Hbf | 00:37 | Berlin |
| RE3 | Berlin Hbf | 00:40 | Bitterfeld | 02:41 | Saxony-Anhalt |
| S2 | Bitterfeld | 02:46 | Leipzig Hbf | 03:15 | Saxony |
| S6 | Leipzig Hbf | 05:06 | Naumburg (Saale) Hbf | 05:55 | |
| RB20 | Naumburg (Saale) Hbf | 06:07 | Weimar | 06:40 | Thuringia |
| RE3 | Weimar | 06:46 | Erfurt Hbf | 07:00 | |
| RE7 | Erfurt Hbf | 07:35 | Ebenhausen (Unterfr) | 09:12 | Bavaria |
| RE7 | Ebenhausen (Unterfr) | 09:17 | Würzburg Hbf | 09:55 | |
| RE8 | Würzburg Hbf | 10:37 | Osterburken | 11:31 | Baden-Württemberg |
| S1 | Osterburken | 11:36 | Hirschhorn (Neckar) | 12:35 | Hesse |
| S2 | Hirschhorn (Neckar) | 13:06 | Kaiserslautern Hbf | 14:59 | Rhineland-Palatinate |
| RB70 | Kaiserslautern Hbf | 15:03 | Homburg (Saar) Hbf | 15:29 | Saarland |

**Most critical change:** Schwerin Hbf, 3 minutes (21:51 → 21:54). If that train is missed, the best way to finish the tour arrives 6 h 3 min later. The same loss follows from a missed train at Nienburg, Reinbek or Bergedorf, and 4 hours at Wittenberge. At Bremen, Hamburg-Harburg, Hamburg Hbf and from Berlin to Ebenhausen a missed train costs nothing (in the Berlin to Ebenhausen part because the night wait in Leipzig absorbs it); at Würzburg and Osterburken it costs 1 h 1 min, at Hirschhorn and Kaiserslautern 22 min.

### Robust plan (at least 10 minutes for every change)

Saturday 5 December 2026, start 11:54 in Homburg (Saar), arrival Sunday 14:05 in Treben-Lehma (Thuringia), 20 trains, **26 h 11 min** (the same as the best plan for Wednesday 2 December). A missed train costs at most 2 hours (first at Landstuhl, 10 minutes to change; the same at most changes up to Schwerin), nothing at Frankfurt, Hanau and Dettingen, 1 hour from Wittenberge to Berlin-Charlottenburg and 27 minutes at Dessau and Leipzig Messe. Full plan in `results.json` (`A_robust`).

### All computed values

| date (timetable year 2026) | 0 min | 3 min | 5 min | 10 min |
|---|---|---|---|---|
| Wednesday 2 December | 23:51 | 24:25 | 24:25 | 26:11 |
| Saturday 5 December | 22:54 | **23:17** | 24:23 | 26:11 |
| Sunday 6 December | | 24:25 | | |

Columns: minimum time for a change inside one station. Every value is the proven optimum for that date and transfer time under the rules below. 0 minutes means the timetable allows a change in the same minute, which is rarely possible in practice; 3 minutes is the published main result.

## Rules

* **Trains:** regional trains covered by the Deutschlandticket. `ticket_rule.json` lists the allowed line prefixes and the operators that are excluded although their trains are in the regional feed (for example Flixtrain, DB Fernverkehr, Eurostar, heritage and narrow-gauge railways). The rule is conservative: when in doubt, a train is excluded.
* **Germany only:** only sections between stops in Germany are used.
* **A state counts** when you get off at a regular stop in it (or start there). Passing through on the train does not count.
* **Changes** only inside one station (the same stop or the same parent station in the feed), with at least the stated minimum time. No walking between stations, no underground, tram or bus.
* **Time** is measured from the departure of the first train to the arrival of the last. Start station, end station and start time are free; the journey may run overnight.
* **Dates:** Wednesday 2, Saturday 5 and Sunday 6 December 2026, all before the timetable change of 13 December, so in timetable year 2026. Each search covers every departure on that date, and the journey may continue into the next day.

## Method

1. `search/assign_states.py` assigns every stop to a state with the official boundaries (VG250).
2. `search/prep.py` builds a list of all train connections (one train from one stop to the next) for one date, keeping only trains allowed by `ticket_rule.json` and stops in Germany.
3. `search/tour.cpp` scans the connections in time order and keeps, for every station, the set of non-dominated states (visited states, start time). A state is dropped only if another one at the same place has visited at least the same states and started no earlier. A lower bound (the shortest possible remaining tour between unvisited states, computed with the Held-Karp method from the fastest direct times) prunes states that cannot beat the best tour found. When the scan ends, the best tour found is optimal.
4. `search/make_plan.py` turns the result into a plan with GTFS trip ids; `search/missed.py` re-runs the exact search from every change to measure what a missed train costs.

## Verification

* `verify.py` is a separate program in plain Python that shares no code with the search. It reads the raw feed and the VG250 boundaries itself, with its own projection and point-in-polygon test, and checks every published plan: the train runs on the date, stops at both stations at the stated times with boarding and alighting allowed, every stop in between is in Germany, the train meets the ticket rule, each change is inside one station with enough time, all 16 states are visited, and the duration is right. Both published plans pass.
* `brute.py` solves small instances by trying every journey, without dominance or bounds. `brute_cases.py` cuts seven such instances from the 5 December data (two to four states in a time window) and compares: all seven agree with the search.

## Comparison with earlier work

| | time | year | rules | comparable |
|---|---|---|---|---|
| this plan | 23:17 scheduled | timetable year 2026 | regional trains only, get off in every state, 3-minute changes inside one station | |
| YouTube video 5lEW1lYIwqA, travelled | 23:53 scheduled (from the plan linked in the video) | summer 2026 | regional trains and city transport, get off in every state; one change planned at −1 minute (the train waited), underground and a walk in Berlin | yes: same timetable year, and this plan also meets those rules |
| gist by delassiter, travelled | 23:25 | 2016 | change trains in every state, "normal passenger trains" | no, other year |
| ice-treff.de thread 659892, planned | 12:48 | 2022 | all trains including long-distance | no, other trains and year |
| ice-treff.de threads 624991/625252, planned | 28:25 | 2020 | 16 capitals, all trains | no, other question |
| rekord-institut.org, travelled | 76:08 | 2019 | 16 capitals, regional trains, round trip from Berlin | no, other question |

The video's journey was travelled in summer 2026; its plan cannot be checked against the December timetable, because 9 of its 16 trains do not run at those times in December (`search/video_check.py`). The comparison is between two plans of the same timetable year, not between a plan and a journey that was travelled.

## Limits

* **A plan, not a journey.** Nobody has travelled this route. A single delay at a tight change can cost hours (see the most critical change).
* **Three dates.** The optimum is proven for 2, 5 and 6 December 2026 only. Other dates of the timetable year can be faster or slower; summer dates cannot be checked any more because the feed covers only the next 30 days.
* **The rules decide the number.** Allowing walks between stations, underground or tram would add options and could make the tour shorter; a longer minimum change time makes it longer (26:11 at 10 minutes).
* **Ticket rule.** Which trains are covered by the Deutschlandticket is not marked in the data. The rule here is conservative; a train it excludes could in fact be allowed and make a faster tour possible.
* **Data quality.** The feed has no `transfers.txt`, so real minimum change times per station are unknown. Platform-specific stops are joined through their parent station; a missing parent link would hide a possible change.
* **Not done in this run:** the variant through all 16 state capitals (a first search over a limited data window found nothing under 36 hours, which is not a proven result) and the variants with all trains including long-distance. No figures are published for them.

## Reproduce

```sh
sh fetch_data.sh                                   # downloads into data/, compares SHA-256
python search/assign_states.py data/rv data/vg250/vg250_ebenen_0101/DE_VG250.gpkg stops_states.json
python search/prep.py data/rv stops_states.json 2026-12-05 conns.txt 1 ticket_rule.json
g++ -O2 -o tour search/tour.cpp
./tour conns.txt states2 180 100000 0 86400 > result.json
python search/make_plan.py result.json conns.txt data/rv alight regional 180 "A paper" 2026-12-05 plan.json
python verify.py plans.json data/rv data/vg250/vg250_ebenen_0101/DE_VG250.gpkg ticket_rule.json
python brute_cases.py conns.txt
```

The URLs serve the current feed ("latest", next 30 days). The published results were computed from the files with the SHA-256 sums in `fetch_data.sh`, fetched 2026-11-27; a later download has other dates and will give other numbers. `plans.json` holds the two published plans with GTFS ids; `results.json` holds every figure above.

## Files

* `results.json`: all results, the plans with lines, stations and coordinates, the missed-train analysis, the cross-checks and the sources.
* `plans.json`: the two published plans in the format `verify.py` reads.
* `verify.py`, `brute.py`, `brute_cases.py`: independent checks.
* `search/`: state assignment, connection list, search, plan output, missed-train analysis, video plan check.
* `ticket_rule.json`: which trains count as Deutschlandticket trains.
* `fetch_data.sh`: download script with checksums. Raw data is not stored in this repository.

## Data and licenses

* Timetable: gtfs.de, Regional Rail Germany (`rv_free`) and Long Distance Rail Germany (`fv_free`), valid 2026-11-21 to 2026-12-21, fetched 2026-11-27 20:29 UTC. License CC BY 4.0. Attribution: DELFI e.V., GTFS.de, OpenStreetMap contributors.
* State boundaries: VG250 (status 2026-01-01), Federal Agency for Cartography and Geodesy. Datenlizenz Deutschland – Namensnennung – Version 2.0. © GeoBasis-DE / BKG (2026).
* Code: MIT license (see `LICENSE`).
