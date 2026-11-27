#!/usr/bin/env python3
"""Independent checker for the bridge-day results. Pure Python 3, no packages, no code shared
with search.py (which uses the `holidays` package and an interval knapsack).

 A. Public holidays: recomputed here from the Easter formula and the state rules; must equal
    the dates stored in results.json.
 B. Every published plan: its vacation days are working days of that year, the number of days is
    within budget, and its score is recounted by simply walking through the calendar.
 C. Optimality: a different algorithm (day-by-day dynamic programme over the states
    'vacation days used / length of the current run of days off / does the run contain vacation')
    recomputes the best possible score for every budget; it must equal the published score.
 F. The same for a calendar with only the nine nationwide holidays; no state may score lower.
 D. Plain brute force for budgets of 1 and 2 days (all 32,000 or so pairs of working days).
 E. The single-block figures quoted in the press (13 days -> 23, 17 days -> 30) are recounted.
Usage: python verify.py [results.json]"""
import json, sys, datetime as dt, itertools, time

def easter(y):
    a = y % 19; b, c = divmod(y, 100); d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451; month, day = divmod(h + l - 7 * m + 114, 31)
    return dt.date(y, month, day + 1)

def public_holidays(y, st):
    E = easter(y); D = dt.timedelta
    hs = {dt.date(y, 1, 1), E - D(2), E + D(1), dt.date(y, 5, 1), E + D(39), E + D(50), dt.date(y, 10, 3), dt.date(y, 12, 25), dt.date(y, 12, 26)}
    if st in ("BW", "BY", "ST"): hs.add(dt.date(y, 1, 6))                       # Heilige Drei Koenige
    if st == "BE" or (st == "MV" and y >= 2023): hs.add(dt.date(y, 3, 8))        # Frauentag
    if st == "BE": hs |= {x for x in (dt.date(2020, 5, 8), dt.date(2025, 5, 8), dt.date(2028, 6, 17)) if x.year == y}   # Berlin's one-off holidays
    if st == "BB": hs |= {E, E + D(49)}                                           # Easter and Whit Sunday
    if st in ("BW", "BY", "HE", "NW", "RP", "SL"): hs.add(E + D(60))              # Fronleichnam
    if st in ("SL", "BY"): hs.add(dt.date(y, 8, 15))                              # Mariae Himmelfahrt (BY: most municipalities)
    if st == "TH": hs.add(dt.date(y, 9, 20))                                      # Weltkindertag
    if st in ("BB", "MV", "SN", "ST", "TH", "HB", "HH", "NI", "SH"): hs.add(dt.date(y, 10, 31))   # Reformationstag
    if st in ("BW", "BY", "NW", "RP", "SL"): hs.add(dt.date(y, 11, 1))            # Allerheiligen
    if st == "SN":                                                                # Buss- und Bettag: Wednesday before 23 Nov
        d = dt.date(y, 11, 22)
        while d.weekday() != 2: d -= D(1)
        hs.add(d)
    return hs

def make_calendar(y, st, pad):
    hs = public_holidays(y - 1, st) | public_holidays(y, st) | public_holidays(y + 1, st)
    d = dt.date(y, 1, 1) - dt.timedelta(days=pad); end = dt.date(y, 12, 31) + dt.timedelta(days=pad); cal = []
    while d <= end:
        cal.append((d, d.weekday() < 5 and d not in hs)); d += dt.timedelta(days=1)
    return cal            # (date, is_working_day)

def recount(cal, y, taken, M):
    """Walk through the calendar: total length of runs of days off that contain a taken day and have >= M days."""
    total = 0; run = 0; has = False
    for d, work in cal:
        off = (not work) or d in taken
        if off:
            run += 1; has = has or d in taken
        else:
            if has and run >= M: total += run
            run = 0; has = False
    if has and run >= M: total += run
    return total

def best_scores(cal, y, nmax, M):
    """Day-by-day DP. State: (vacation days used, run length capped at CAP, run contains vacation).
    Value: best score counted so far, where a run with vacation is credited as soon as it reaches M days."""
    CAP = max(M, 10); NEG = -1
    cur = {(0, 0, 0): 0}
    for d, work in cal:
        nxt = {}
        def put(key, val):
            if nxt.get(key, NEG) < val: nxt[key] = val
        for (j, r, hv), val in cur.items():
            if not work or (d.year == y and j < nmax):         # day off: free day, or take vacation
                nj = j if not work else j + 1; nhv = 1 if (hv or work) else 0
                nr = min(r + 1, CAP); add = 0
                if nhv:
                    if hv:  add = (M if r + 1 == M else (1 if r + 1 > M else 0)) if r < CAP else 1
                    else:   add = (r + 1) if r + 1 >= M else 0      # run just received its first vacation day
                    if hv and r >= CAP: add = 1
                put((nj, nr, nhv), val + add)
            if work:                                             # go to work: the run ends
                put((j, 0, 0), val)
        cur = nxt
    best = [0] * (nmax + 1)
    for (j, r, hv), val in cur.items():
        if val > best[j]: best[j] = val
    for n in range(1, nmax + 1): best[n] = max(best[n], best[n - 1])
    return best

if __name__ == "__main__":
    R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results.json", encoding="utf-8")); pad = R["pad_days"]
    t0 = time.time(); nplans = 0
    for year, states in R["years"].items():
        y = int(year)
        for st, e in states.items():
            mine = {d.isoformat() for d in public_holidays(y, st)}
            assert mine == set(e["holidays"]), ("holidays differ", y, st, sorted(mine ^ set(e["holidays"])))
            cal = make_calendar(y, st, pad); workdays = {d for d, w in cal if w and d.year == y}
            assert len(workdays) == e["working_days"]
            for goal, tab in e["goals"].items():
                M = int(goal.rsplit("_", 1)[1]); nmax = max(map(int, tab))
                best = best_scores(cal, y, nmax, M)
                for n, plan in tab.items():
                    taken = {dt.date.fromisoformat(x) for b in plan["blocks"] for x in b["take"]}
                    assert taken <= workdays and len(taken) <= int(n), (y, st, goal, n)
                    assert recount(cal, y, taken, M) == plan["score"] == best[int(n)], ("score/optimality", y, st, goal, n, plan["score"], best[int(n)])
                    nplans += 1
            for n, s in e["longest_single_block"].items():      # E: longest single run with <= n vacation days
                bestL = 0
                for i in range(len(cal)):
                    if i and not cal[i - 1][1]: continue          # run must start right after a worked day
                    used = 0; j = i
                    while j < len(cal):
                        if cal[j][1]:
                            if cal[j][0].year != y or used == int(n): break
                            used += 1
                        j += 1
                    if used: bestL = max(bestL, j - i)
                assert bestL == s["days_off"], (y, st, n, bestL, s)
        print(f"OK {year}: holidays recomputed, all plans valid and recounted, optimum confirmed by a second algorithm, 16 states")
    # F: calendar with only the nine nationwide holidays (a lower bound for every state)
    for year, e in R.get("nationwide_holidays_only", {}).items():
        y = int(year); assert {d.isoformat() for d in public_holidays(y, "")} == set(e["holidays"]) and len(e["holidays"]) == 9
        cal = make_calendar(y, "", pad); workdays = {d for d, w in cal if w and d.year == y}
        for goal, tab in e["goals"].items():
            M = int(goal.rsplit("_", 1)[1]); best = best_scores(cal, y, max(map(int, tab)), M)
            for n, plan in tab.items():
                taken = {dt.date.fromisoformat(x) for b in plan["blocks"] for x in b["take"]}
                assert taken <= workdays and len(taken) <= int(n)
                assert recount(cal, y, taken, M) == plan["score"] == best[int(n)], ("nationwide", y, goal, n)
                nplans += 1
        for st, se in R["years"][year].items():                   # every state has these nine holidays, so it can never do worse
            for goal in ("min_block_4", "min_block_9"):
                assert all(se["goals"][goal][n]["score"] >= e["goals"][goal][n]["score"] for n in e["goals"][goal]), (y, st, goal)
        g = e["goals"]
        print(f"OK {year}, nationwide holidays only: 28 vacation days -> {g['min_block_9']['28']['score']} days off in breaks of 9+ days, "
              f"{g['min_block_4']['28']['score']} in breaks of 4+ days, {g['min_block_1']['28']['score']} counting every break; no state is below these values")
    # D: brute force for 1 and 2 vacation days
    for st in ("BW", "BE", "SN", "NI"):
        cal = make_calendar(2027, st, pad); wd = sorted(d for d, w in cal if w and d.year == 2027)
        for M in (4, 9):
            b1 = max(recount(cal, 2027, {a}, M) for a in wd)
            b2 = max(recount(cal, 2027, {a, b}, M) for a, b in itertools.combinations(wd, 2))
            tab = R["years"]["2027"][st]["goals"][f"min_block_{M}"]
            assert tab["1"]["score"] == b1 and tab["2"]["score"] == max(b1, b2), (st, M, b1, b2)
    print("OK brute force over every single day and every pair of days (2027; BW, BE, SN, NI) agrees")
    print(f"ALL CHECKS PASSED ({nplans} plans, {time.time()-t0:.0f}s)")
