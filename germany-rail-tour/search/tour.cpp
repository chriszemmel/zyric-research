// Exact search for the fastest timetable tour that visits all targets (16 states or 16 capitals).
//
// Connection scan over one day's connections in departure order. A label is a partial journey:
// the set of targets visited (bit mask) and the departure time of its first train ("start").
// For a fixed mask a label with a later start is never worse, so each station keeps, per mask,
// only the latest start (plus: a label is dropped if an equal-or-better one became available no
// later). Every start time is covered, because every departing connection may begin a journey.
// Pruning (cannot remove an optimal tour): a label is dropped when its elapsed time plus a lower
// bound for the remaining targets is not below the best duration found so far (or the given cap).
// The lower bound is the largest, over remaining targets, of the shortest pure riding time from
// the current station to that target (static graph of minimum connection times, no waiting).
//
// Modes: states1 = a train stopping at a regular stop in the state counts (on board is enough);
//        states2 = you must alight (or start) at a stop in the state;
//        caps    = a regular stop inside the capital's municipality counts (on board is enough).
// Usage: tour <connections.txt> <mode> <transfer_seconds> <cap_seconds> <start_from> <start_to>
#include <bits/stdc++.h>
using namespace std;

struct Conn { int dep, arr, u, v, trip; bool board, alight, ucnt, vcnt; };
struct Label { int parent; int boardConn; int alightConn; uint16_t mask; int start; };

int main(int argc, char** argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    string mode = argv[2]; int T = atoi(argv[3]); int CAP = atoi(argv[4]);
    int S0 = atoi(argv[5]), S1 = atoi(argv[6]);
    // optional fixed start: a traveller already under way, at station FN with mask FM, journey begun at FS,
    // available from time FA (missed-connection analysis: FA = just after the missed train left)
    bool fixed = argc >= 11; int FN = 0, FM = 0, FS = 0, FA = 0;
    if (fixed) { FN = atoi(argv[7]); FM = atoi(argv[8]); FS = atoi(argv[9]); FA = atoi(argv[10]); }
    ifstream in(argv[1]); string line;
    vector<int> st, cap; vector<string> name; vector<Conn> C;
    while (getline(in, line)) {
        if (line[0] == 'N') {
            istringstream ss(line.substr(2)); int i, s, c; ss >> i >> s >> c; string rest; getline(ss, rest);
            st.push_back(s); cap.push_back(c); name.push_back(rest.size() ? rest.substr(1) : "");
        } else {
            Conn c; int b, a, uc, vc; istringstream ss(line.substr(2));
            ss >> c.dep >> c.arr >> c.u >> c.v >> c.trip >> b >> a >> uc >> vc;
            c.board = b; c.alight = a; c.ucnt = uc; c.vcnt = vc; C.push_back(c);
        }
    }
    int N = st.size(); int ntrip = 0; for (auto& c : C) ntrip = max(ntrip, c.trip + 1);
    bool caps = mode == "caps";
    // PRESET: targets treated as already visited (for small test instances)
    uint16_t PRESET = getenv("PRESET") ? (uint16_t)atoi(getenv("PRESET")) : 0;
    auto bit = [&](int n) -> uint16_t { int t = caps ? cap[n] : st[n]; return t ? (uint16_t)(1u << (t - 1)) : 0; };
    const uint16_t FULL = 0xFFFF;

    // lower bounds: rideTo[t][n] = minimum riding time from n to any station of target t
    vector<vector<pair<int,int>>> radj(N);
    { map<pair<int,int>, int> best;
      for (auto& c : C) if (c.u != c.v) { auto k = make_pair(c.u, c.v); int d = c.arr - c.dep; auto it = best.find(k); if (it == best.end() || d < it->second) best[k] = d; }
      for (auto& [k, d] : best) radj[k.second].push_back({k.first, d}); }
    vector<vector<int>> rideTo(16, vector<int>(N, INT_MAX / 4));
    for (int t = 0; t < 16; t++) {
        auto& D = rideTo[t]; priority_queue<pair<int,int>, vector<pair<int,int>>, greater<>> pq;
        for (int n = 0; n < N; n++) if ((caps ? cap[n] : st[n]) == t + 1) { D[n] = 0; pq.push({0, n}); }
        while (!pq.empty()) { auto [d, n] = pq.top(); pq.pop(); if (d > D[n]) continue;
            for (auto [m, w] : radj[n]) if (d + w < D[m]) { D[m] = d + w; pq.push({D[m], m}); } }
    }
    // target-to-target minimum riding time, then the shortest static path through any set of targets
    // starting at a given target (Held-Karp over 2^16 subsets). Static times never exceed real ones.
    const int INF = INT_MAX / 4;
    vector<array<int,16>> tt(16);
    for (int a = 0; a < 16; a++) for (int b2 = 0; b2 < 16; b2++) {
        int m = INF; for (int n = 0; n < N; n++) if ((caps ? cap[n] : st[n]) == a + 1) m = min(m, rideTo[b2][n]);
        tt[a][b2] = a == b2 ? 0 : m; }
    // hp[mask][t]: min static time to visit every target in mask, starting at target t (t in mask)
    vector<array<int,16>> hp(1 << 16);
    for (int m = 1; m < (1 << 16); m++) for (int t = 0; t < 16; t++) {
        if (!(m >> t & 1)) { hp[m][t] = INF; continue; }
        int r = m & ~(1 << t); if (!r) { hp[m][t] = 0; continue; }
        int bst = INF; for (int u = 0; u < 16; u++) if (r >> u & 1) bst = min(bst, tt[t][u] + hp[r][u]);
        hp[m][t] = bst; }
    auto lb = [&](int n, uint16_t mask) {
        int rem = (~mask) & 0xFFFF; if (!rem) return 0; int b = INF;
        for (int t = 0; t < 16; t++) if (rem >> t & 1) b = min(b, rideTo[t][n] + hp[rem][t]);
        return b; };

    { int g = INF; for (int t = 0; t < 16; t++) g = min(g, hp[0xFFFF][t]); fprintf(stderr, "static lower bound for the whole tour: %d:%02d\n", g / 3600, g / 60 % 60); }
    vector<Label> L; L.reserve(1 << 22);
    // per station: available labels (mask -> label id), and best start ever seen per mask
    // Pareto sets: an entry (mask, start) is dropped when another has a superset mask and a start no earlier.
    struct PE { uint16_t mask; int start; int id; };
    auto dominated = [](const vector<PE>& v, uint16_t m, int s) { for (auto& e : v) if ((e.mask & m) == m && e.start >= s) return true; return false; };
    auto insertP = [](vector<PE>& v, uint16_t m, int s, int id) {
        size_t k = 0; for (size_t i = 0; i < v.size(); i++) if (!((v[i].mask & m) == v[i].mask && v[i].start <= s)) v[k++] = v[i];
        v.resize(k); v.push_back({m, s, id}); };
    vector<vector<PE>> avail(N), seen(N);
    // per trip: on-board labels, mask -> (start, origin label, boarding connection)
    vector<vector<PE>> onb(ntrip);           // id = index into OBI
    struct OBI { int origin, boardConn; }; vector<OBI> obi; obi.reserve(1 << 22);
    // pending arrivals become available after the transfer time
    priority_queue<tuple<int,int,int>, vector<tuple<int,int,int>>, greater<>> pend; // (time, node, label)
    int best = CAP; int bestLabel = -1; long long pushes = 0, boards = 0;
    if (fixed) { L.push_back({-1, -1, -1, (uint16_t)FM, FS}); pend.push({FA, FN, 0}); }
    auto t0 = chrono::steady_clock::now();

    for (int ci = 0; ci < (int)C.size(); ci++) {
        const Conn& c = C[ci];
        while (!pend.empty() && get<0>(pend.top()) <= c.dep) {
            auto [tm, n, li] = pend.top(); pend.pop();
            if (!dominated(avail[n], L[li].mask, L[li].start)) insertP(avail[n], L[li].mask, L[li].start, li);
        }
        auto& ob = onb[c.trip];
        auto add_onboard = [&](uint16_t m, int start, int origin, int bc) {
            if (c.dep - start + lb(c.u, m) >= best) return;
            if (dominated(ob, m, start)) return;
            obi.push_back({origin, bc}); insertP(ob, m, start, (int)obi.size() - 1);
        };
        if (c.board) {
            // start a new journey here, or board with a label available at u
            if (c.dep >= S0 && c.dep < S1) {
                uint16_t m0 = PRESET | (c.ucnt ? bit(c.u) : 0);
                if (mode == "states2") m0 = PRESET | bit(c.u);   // being at the start station counts
                add_onboard(m0, c.dep, -1, ci);
            }
            auto& A = avail[c.u]; size_t k = 0;
            for (size_t i = 0; i < A.size(); i++) { if (c.dep - A[i].start < best) A[k++] = A[i]; }
            A.resize(k);
            for (auto& e : A) {
                uint16_t m = e.mask; if (mode != "states2" && c.ucnt) m |= bit(c.u);
                add_onboard(m, e.start, e.id, ci); boards++;
            }
        }
        if (ob.empty()) continue;
        // ride to v: in states1/caps the stop at v counts for everyone on board
        if (mode != "states2" && c.vcnt) {
            uint16_t b = bit(c.v);
            if (b) {
                vector<PE> cur; cur.swap(ob);
                for (auto& e : cur) { uint16_t m = e.mask | b; if (!dominated(ob, m, e.start)) insertP(ob, m, e.start, e.id); }
            }
        }
        // alight at v
        if (c.alight) {
            size_t k = 0;
            for (size_t i = 0; i < ob.size(); i++) if (c.arr - ob[i].start < best) ob[k++] = ob[i];
            ob.resize(k);
            for (auto& e : ob) {
                const OBI& o = obi[e.id];
                uint16_t m = e.mask; if (c.vcnt) m |= bit(c.v);          // only a regular stop counts
                if (m == FULL) {
                    int d = c.arr - e.start;
                    if (d < best) { best = d; L.push_back({o.origin, o.boardConn, ci, m, e.start}); bestLabel = L.size() - 1;
                        fprintf(stderr, "  found %d:%02d (start %d)\n", d / 3600, d / 60 % 60, e.start); }
                    continue;
                }
                if (c.arr - e.start + lb(c.v, m) >= best) continue;
                auto& Sn = seen[c.v];
                for (size_t i = 0, j = 0; i < Sn.size(); i++) { if (c.arr - Sn[i].start < best) Sn[j++] = Sn[i]; if (i + 1 == Sn.size()) Sn.resize(j); }
                if (!dominated(Sn, m, e.start)) {
                    L.push_back({o.origin, o.boardConn, ci, m, e.start}); insertP(Sn, m, e.start, (int)L.size() - 1);
                    pend.push({c.arr + T, c.v, (int)L.size() - 1}); pushes++;
                }
            }
        }
    }
    double secs = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    printf("{\"mode\":\"%s\",\"transfer_s\":%d,\"cap_s\":%d,\"best_s\":%d,\"labels\":%zu,\"pushes\":%lld,\"boardings\":%lld,\"seconds\":%.1f",
           mode.c_str(), T, CAP, bestLabel < 0 ? -1 : best, L.size(), pushes, boards, secs);
    printf(",\"legs\":[");
    vector<int> chain; for (int li = bestLabel; li >= 0; li = L[li].parent) if (L[li].boardConn >= 0) chain.push_back(li);
    reverse(chain.begin(), chain.end());
    for (size_t k = 0; k < chain.size(); k++) {
        const Label& l = L[chain[k]]; const Conn& b = C[l.boardConn]; const Conn& a = C[l.alightConn];
        auto esc = [](string s) { string o; for (char ch : s) { if (ch == '"' || ch == '\\') o += '\\'; o += ch; } return o; };
        printf("%s{\"trip\":%d,\"from\":\"%s\",\"dep\":%d,\"to\":\"%s\",\"arr\":%d,\"board_conn\":%d,\"alight_conn\":%d}", k ? "," : "",
               b.trip, esc(name[b.u]).c_str(), b.dep, esc(name[a.v]).c_str(), a.arr, l.boardConn, l.alightConn);
    }
    printf("]}\n");
}
