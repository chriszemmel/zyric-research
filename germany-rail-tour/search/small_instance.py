"""Cut a small test instance: only connections between stations of the given states, departing in a window."""
import sys
src, out, states, t0, t1 = sys.argv[1], sys.argv[2], set(map(int, sys.argv[3].split(","))), int(sys.argv[4]), int(sys.argv[5])
st = {}
with open(src, encoding="utf-8") as f, open(out, "w", encoding="utf-8") as g:
    for line in f:
        if line[0] == "N":
            p = line.split(" ", 4); st[int(p[1])] = int(p[2]); g.write(line)
        else:
            p = line.split(); dep, arr, u, v = int(p[1]), int(p[2]), int(p[3]), int(p[4])
            if st[u] in states and st[v] in states and t0 <= dep and arr <= t1: g.write(line)
