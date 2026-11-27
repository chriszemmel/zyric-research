"""Brueckentage: provably optimal vacation plans for every German state.

A plan is a set of at most N vacation days placed on working days (Mon-Fri, no public holiday)
of one calendar year. A BLOCK is a maximal run of consecutive days off (weekend, public holiday
or vacation). The score of a plan is the total number of days in blocks that contain at least
one vacation day and are at least M days long.
Method here: every possible block is an interval [a, b] whose neighbours a-1 and b+1 are worked
days; its cost is the number of working days inside. Choosing non-touching blocks with total
cost <= N and maximal total length is a knapsack over intervals, solved exactly by dynamic
programming. Public holidays come from the `holidays` package (the verifier computes them itself).
Usage: python search.py   -> results.json"""
import datetime as dt, json, sys
import holidays as hol

STATES = {"BW": "Baden-Württemberg", "BY": "Bayern", "BE": "Berlin", "BB": "Brandenburg", "HB": "Bremen", "HH": "Hamburg",
          "HE": "Hessen", "MV": "Mecklenburg-Vorpommern", "NI": "Niedersachsen", "NW": "Nordrhein-Westfalen", "RP": "Rheinland-Pfalz",
          "SL": "Saarland", "SN": "Sachsen", "ST": "Sachsen-Anhalt", "SH": "Schleswig-Holstein", "TH": "Thüringen"}
PAD = 14   # context days before 1 Jan and after 31 Dec (no vacation there, but free days count if they touch a block)

def calendar(year, state):
    """List of (date, kind): 'W' working day, 'F' free (weekend/holiday); plus holiday names."""
    h = {}
    for y in (year - 1, year, year + 1):
        h.update(hol.Germany(subdiv=state, years=y, language="de"))
        if state == "BY": h[dt.date(y, 8, 15)] = "Mariä Himmelfahrt"     # holiday in most Bavarian municipalities; not in the package default
    start = dt.date(year, 1, 1) - dt.timedelta(days=PAD); end = dt.date(year, 12, 31) + dt.timedelta(days=PAD)
    days = []; d = start
    while d <= end:
        free = d.weekday() >= 5 or d in h
        days.append((d, "F" if free else "W"))
        d += dt.timedelta(days=1)
    names = {d.isoformat(): h[d] for d in h if d.year == year}
    return days, names

def national_calendar(year):
    """Calendar with only the nine holidays that apply in all of Germany (lower bound for every state)."""
    h = {}
    for y in (year - 1, year, year + 1): h.update(hol.Germany(years=y, language="de"))
    start = dt.date(year, 1, 1) - dt.timedelta(days=PAD); end = dt.date(year, 12, 31) + dt.timedelta(days=PAD)
    days = []; d = start
    while d <= end:
        days.append((d, "F" if (d.weekday() >= 5 or d in h) else "W")); d += dt.timedelta(days=1)
    return days, {d.isoformat(): h[d] for d in h if d.year == year}

def national_entry(year):
    days, names = national_calendar(year)
    e = {"name": "nationwide holidays only", "holidays": names, "working_days": sum(1 for d, k in days if k == "W" and d.year == year), "goals": {}}
    for M in (1, 4, 9):
        best = optimise(days, year, 35, M)
        e["goals"][f"min_block_{M}"] = {str(n): {"score": best[n][0], "blocks": best[n][1]} for n in range(1, 36)}
    return e

def optimise(days, year, nmax, M, need_long=0):
    """Returns best[n] = (score, blocks) for n = 0..nmax. Interval knapsack.
    need_long > 0: at least one block of that many days is required."""
    T = len(days); kind = [k for _, k in days]; inyear = [d.year == year for d, _ in days]
    # candidate blocks: a-1 worked, b+1 worked, all working days inside are vacation (must be in the year)
    blocks_by_end = [[] for _ in range(T)]
    for a in range(1, T - 1):
        if kind[a - 1] != "W": continue
        cost = 0
        for b in range(a, T - 1):
            if kind[b] == "W":
                if not inyear[b]: break
                cost += 1
                if cost > nmax: break
            if kind[b + 1] == "W" and cost > 0:
                L = b - a + 1
                blocks_by_end[b].append((a, cost, L if L >= M else 0, L))
    NEG = -10 ** 9
    flags = 2 if need_long else 1
    # f[d][j][g]: best score using blocks that end at day <= d, exactly j vacation days, g = long block present
    f = [[[NEG] * flags for _ in range(nmax + 1)] for _ in range(T)]
    choice = [[[None] * flags for _ in range(nmax + 1)] for _ in range(T)]
    for d in range(T):
        for j in range(nmax + 1):
            for g in range(flags):
                best = f[d - 1][j][g] if d > 0 else (0 if (j == 0 and g == 0) else NEG); ch = None
                for a, cost, val, L in blocks_by_end[d]:
                    if cost > j: continue
                    isl = 1 if (need_long and L >= need_long) else 0
                    for g0 in range(flags):
                        if (g0 | isl) != g: continue
                        # previous blocks must end at <= a-2 (day a-1 is worked)
                        prev = f[a - 2][j - cost][g0] if a >= 2 else (0 if (j - cost == 0 and g0 == 0) else NEG)
                        if prev > NEG and prev + val > best: best = prev + val; ch = (a, cost, g0)
                f[d][j][g] = best; choice[d][j][g] = ch
    out = {}
    G = flags - 1
    for n in range(nmax + 1):
        # best with at most n days
        bj = max(range(n + 1), key=lambda j: (f[T - 1][j][G], -j))
        sc = f[T - 1][bj][G]
        if sc <= NEG // 2: out[n] = None; continue
        blocks = []; d = T - 1; j = bj; g = G
        while d >= 0 and (j > 0 or g > 0):
            ch = choice[d][j][g]
            if ch is None: d -= 1; continue
            a, cost, g0 = ch
            blocks.append((a, d, cost)); j -= cost; g = g0; d = a - 2
        blocks.reverse()
        out[n] = (sc, [{"from": days[a][0].isoformat(), "to": days[b][0].isoformat(), "days_off": b - a + 1, "vacation_days": c,
                        "take": [days[i][0].isoformat() for i in range(a, b + 1) if kind[i] == "W"]} for a, b, c in blocks])
    return out

if __name__ == "__main__":
    res = {"experiment": "bridge-days", "pad_days": PAD, "definition": __doc__.split("Method here")[0].strip(), "years": {}}
    for year in (2027, 2028):
        res["years"][year] = {}
        for st in STATES:
            days, names = calendar(year, st)
            entry = {"name": STATES[st], "holidays": names, "working_days": sum(1 for d, k in days if k == "W" and d.year == year), "goals": {}}
            for M in (4, 9):
                best = optimise(days, year, 35, M)
                entry["goals"][f"min_block_{M}"] = {str(n): {"score": best[n][0], "blocks": best[n][1]} for n in range(1, 36)}
            single = {}
            for n in (5, 10, 13, 17, 20):
                # longest single block with at most n vacation days
                bl = optimise(days, year, n, 1, need_long=0)
                kind = [k for _, k in days]
                # brute: best single interval
                bestL = 0; bestb = None
                T = len(days)
                for a in range(1, T - 1):
                    if kind[a - 1] != "W": continue
                    c = 0
                    for b in range(a, T - 1):
                        if kind[b] == "W":
                            if days[b][0].year != year: break
                            c += 1
                            if c > n: break
                        if kind[b + 1] == "W" and c > 0 and b - a + 1 > bestL: bestL = b - a + 1; bestb = (a, b, c)
                single[str(n)] = {"days_off": bestL, "from": days[bestb[0]][0].isoformat(), "to": days[bestb[1]][0].isoformat(), "vacation_days": bestb[2]}
            entry["longest_single_block"] = single
            res["years"][year][st] = entry
            g9 = entry["goals"]["min_block_9"]; g4 = entry["goals"]["min_block_4"]
            print(year, st, "workdays", entry["working_days"], "| M=9: 10→", g9["10"]["score"], "20→", g9["20"]["score"], "28→", g9["28"]["score"], "30→", g9["30"]["score"],
                  "| M=4: 28→", g4["28"]["score"], "30→", g4["30"]["score"], "| single 13→", single["13"]["days_off"], "17→", single["17"]["days_off"], flush=True)
    res["nationwide_holidays_only"] = {str(y): national_entry(y) for y in (2027, 2028)}
    json.dump(res, open("results.json", "w"), indent=1, ensure_ascii=False)
