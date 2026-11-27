"""Missed-connection analysis for a published plan: for every change, assume the planned next train is
missed (you are at the station just after it left) and compute, with the exact search (tour, fixed
start), the earliest time the tour can still be completed. Reports the new arrival and the delay.
Usage: python missed.py plan.json connections.txt stops_states.json mode transfer_s out.json
"""
import json, subprocess, sys, datetime as dt

def main(plan_f, conn, states_f, mode, T, out):
    P = json.load(open(plan_f, encoding="utf-8")); S = json.load(open(states_f, encoding="utf-8"))
    nodes = {}
    for line in open(conn + ".nodes.tsv", encoding="utf-8"):
        i, n = line.rstrip("\n").split("\t"); nodes[n] = int(i)
    D = dt.date.fromisoformat(P["date"])
    rel = lambda L, key: (dt.date.fromisoformat(L["service_date"]) - D).days * 86400 + L[key]
    station = lambda sid: S[sid]["parent"] or sid
    bit = lambda sid: 0 if S[sid]["state"] == "abroad" else 1 << (int(S[sid]["state"]) - 1)
    legs = P["legs"]; start = rel(legs[0], "dep_s"); end = rel(legs[-1], "arr_s")
    mask = bit(legs[0]["from_stop_id"]); rows = []
    for k in range(1, len(legs)):
        mask |= bit(legs[k - 1]["to_stop_id"])           # alight rule: the station you got off at counts
        x = nodes[station(legs[k]["from_stop_id"])]
        missed_dep = rel(legs[k], "dep_s")
        r = subprocess.run(["./tour", conn, mode, str(T), str(4 * 86400), "1", "0", str(x), str(mask), str(start), str(missed_dep + 1)],
                           capture_output=True, text=True, cwd=sys.path[0] or ".")
        res = json.loads(r.stdout)
        new_end = start + res["best_s"] if res["best_s"] >= 0 else None
        nxt = res["legs"][0] if res["legs"] else None
        rows.append({"change": k, "at": legs[k]["from"], "missed_train_dep_s": missed_dep,
                     "next_option_dep_s": nxt["dep"] if nxt else None, "next_option_to": nxt["to"] if nxt else None,
                     "new_arrival_s": new_end, "delay_s": (new_end - end) if new_end is not None else None})
        print(k, legs[k]["from"], "->", "no completion in data window" if new_end is None else f"+{(new_end - end) // 60} min", flush=True)
    json.dump({"plan": P["name"], "planned_arrival_s": end, "changes": rows}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(*sys.argv[1:7])
