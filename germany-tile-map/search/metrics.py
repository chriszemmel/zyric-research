"""Quality measures for a square tile map. Pure Python, no dependencies.
grid: dict code -> (row, col); rows grow southwards, cols grow eastwards.
geo:  {"units": {code: {"x_km","y_km"}}, "adjacent": [[a,b],...]}

contact strength of two tiles: 2 = share an edge, 1 = share only a corner, 0 = apart.
neighbour error (in half points):
    true neighbours     : 2 - strength   (0 if they share an edge, 1 corner only, 2 apart)
    not neighbours      : strength       (2 if they share an edge, 1 corner only, 0 apart)
flip: two units whose centres differ by more than MARGIN_KM north-south (east-west)
      but are drawn in the opposite vertical (horizontal) order.
tie:  same, but drawn in the same row (column) - not wrong, just uninformative.
"""
MARGIN_KM = 50.0
def strength(p, q):
    dr, dc = abs(p[0] - q[0]), abs(p[1] - q[1])
    if dr + dc == 1: return 2
    if dr == 1 and dc == 1: return 1
    return 0
def connected(grid):
    cells = set(map(tuple, grid.values())); start = next(iter(cells)); seen = {start}; stack = [start]
    while stack:
        r, c = stack.pop()
        for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if q in cells and q not in seen: seen.add(q); stack.append(q)
    return len(seen) == len(cells)
def evaluate(grid, geo, margin=MARGIN_KM):
    codes = sorted(geo["units"])
    assert sorted(grid) == codes, "grid must contain exactly the units"
    assert len(set(map(tuple, grid.values()))) == len(codes), "two tiles on one cell"
    adj = {tuple(sorted(e)) for e in geo["adjacent"]}
    err = 0; kept_edge = kept_corner = lost = false_edge = false_corner = 0
    flips, ties = [], []
    for i, a in enumerate(codes):
        for b in codes[i + 1:]:
            s = strength(grid[a], grid[b])
            if (a, b) in adj:
                err += 2 - s
                if s == 2: kept_edge += 1
                elif s == 1: kept_corner += 1
                else: lost += 1
            else:
                err += s
                if s == 2: false_edge += 1
                elif s == 1: false_corner += 1
            ua, ub = geo["units"][a], geo["units"][b]
            dy = ua["y_km"] - ub["y_km"]; dx = ua["x_km"] - ub["x_km"]
            dr = grid[a][0] - grid[b][0]; dc = grid[a][1] - grid[b][1]
            if abs(dy) > margin:
                if dy * dr > 0: flips.append([a, b, "NS"])
                elif dr == 0: ties.append([a, b, "NS"])
            if abs(dx) > margin:
                if dx * dc < 0: flips.append([a, b, "EW"])
                elif dc == 0: ties.append([a, b, "EW"])
    rows = [p[0] for p in grid.values()]; cols = [p[1] for p in grid.values()]
    return {"error_half_points": err, "neighbours_edge": kept_edge, "neighbours_corner": kept_corner,
            "neighbours_lost": lost, "false_edge": false_edge, "false_corner": false_corner,
            "flips": len(flips), "flip_list": flips, "ties": len(ties),
            "rows": max(rows) - min(rows) + 1, "cols": max(cols) - min(cols) + 1,
            "connected": connected(grid)}
def show(grid):
    rows = [p[0] for p in grid.values()]; cols = [p[1] for p in grid.values()]
    inv = {tuple(v): k for k, v in grid.items()}
    out = []
    for r in range(min(rows), max(rows) + 1):
        out.append(" ".join((inv.get((r, c), "..")[-2:]).rjust(2) for c in range(min(cols), max(cols) + 1)))
    return "\n".join(out)
