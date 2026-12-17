import os

# '#' and '\n' -> '0', everything else ('.', 'S', 'E') -> '1'
TAB = bytes(48 if i in (35, 10) else 49 for i in range(256))


def solve_cell(m, w, s, probe):
    """Level-by-level BFS on a flat bytearray. The newline at each row end
    is the wall column, and a padding row of walls at the end absorbs
    negative-index moves off the top/left edges. Returns None when the
    probe at level 64 finds a wide frontier on a large maze: the caller
    then restarts with the bidirectional search, which wins there."""
    g = bytearray(m)
    g += b"#" * (w + 1)
    g[s] = 35
    frontier = [s]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        app = nxt.append
        for u in frontier:
            v = u - 1
            c = g[v]
            if c == 46:
                g[v] = 35
                app(v)
            elif c == 69:
                return dist
            v = u + 1
            c = g[v]
            if c == 46:
                g[v] = 35
                app(v)
            elif c == 69:
                return dist
            v = u - w
            c = g[v]
            if c == 46:
                g[v] = 35
                app(v)
            elif c == 69:
                return dist
            v = u + w
            c = g[v]
            if c == 46:
                g[v] = 35
                app(v)
            elif c == 69:
                return dist
        frontier = nxt
        if probe and dist == 64 and len(frontier) >= 16:
            return None
    return -1


def solve_bidir(m, w, s, t):
    """Bidirectional BFS, expanding the smaller frontier one level at a
    time. dist[] holds each visited cell's distance from its own side,
    so a contact gives an exact candidate; the search stops once the
    two frontier depths can no longer beat the best candidate."""
    g = bytearray(m)
    g += b"#" * (w + 1)
    g[s] = 97
    g[t] = 98
    dist = [0] * (len(m) + w + 1)
    qa = [s]
    qb = [t]
    ha = hb = 0
    da = db = 0
    best = 1 << 30
    while ha < len(qa) and hb < len(qb):
        if da + db + 1 >= best:
            break
        if len(qa) - ha <= len(qb) - hb:
            end = len(qa)
            da += 1
            app = qa.append
            while ha < end:
                u = qa[ha]
                ha += 1
                v = u - 1
                c = g[v]
                if c == 46:
                    g[v] = 97
                    dist[v] = da
                    app(v)
                elif c == 98:
                    cand = da + dist[v]
                    if cand < best:
                        best = cand
                v = u + 1
                c = g[v]
                if c == 46:
                    g[v] = 97
                    dist[v] = da
                    app(v)
                elif c == 98:
                    cand = da + dist[v]
                    if cand < best:
                        best = cand
                v = u - w
                c = g[v]
                if c == 46:
                    g[v] = 97
                    dist[v] = da
                    app(v)
                elif c == 98:
                    cand = da + dist[v]
                    if cand < best:
                        best = cand
                v = u + w
                c = g[v]
                if c == 46:
                    g[v] = 97
                    dist[v] = da
                    app(v)
                elif c == 98:
                    cand = da + dist[v]
                    if cand < best:
                        best = cand
        else:
            end = len(qb)
            db += 1
            app = qb.append
            while hb < end:
                u = qb[hb]
                hb += 1
                v = u - 1
                c = g[v]
                if c == 46:
                    g[v] = 98
                    dist[v] = db
                    app(v)
                elif c == 97:
                    cand = db + dist[v]
                    if cand < best:
                        best = cand
                v = u + 1
                c = g[v]
                if c == 46:
                    g[v] = 98
                    dist[v] = db
                    app(v)
                elif c == 97:
                    cand = db + dist[v]
                    if cand < best:
                        best = cand
                v = u - w
                c = g[v]
                if c == 46:
                    g[v] = 98
                    dist[v] = db
                    app(v)
                elif c == 97:
                    cand = db + dist[v]
                    if cand < best:
                        best = cand
                v = u + w
                c = g[v]
                if c == 46:
                    g[v] = 98
                    dist[v] = db
                    app(v)
                elif c == 97:
                    cand = db + dist[v]
                    if cand < best:
                        best = cand
    return best if best < 1 << 30 else -1


def solve_bitset(m, w, s, t, manhattan):
    """BFS over Python integers used as bit sets: one bit per byte of the
    maze text, newline bytes included as the wall column. Each level is
    four shifts and a mask, all in C. Returns None to bail out when the
    path proves to be a long narrow corridor (many levels past the
    Manhattan bound, tiny frontier), where cell BFS is far cheaper."""
    n = len(m)
    if s > n // 2:
        # Mirror the maze so the visited region sits in the high bits;
        # the remaining-cells integer then shrinks as the search runs.
        m = m[::-1]
        s = n - 1 - s
        t = n - 1 - t
    rem = int(m.translate(TAB), 2)
    f = 1 << (n - 1 - s)
    target = 1 << (n - 1 - t)
    rem ^= f
    dist = 0
    bail = 3 * manhattan + 256
    while f:
        dist += 1
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & rem
        if f & target:
            return dist
        rem ^= f
        if dist > bail and not dist & 255 and f.bit_count() < 48:
            return None
    return -1


def has_open_neighbor(m, w, rows, cols, i):
    r, c = divmod(i, w)
    return (
        (c > 0 and m[i - 1] != 35)
        or (c < cols - 1 and m[i + 1] != 35)
        or (r > 0 and m[i - w] != 35)
        or (r < rows - 1 and m[i + w] != 35)
    )


def solve(m):
    nl = m.find(b"\n")
    cols = nl if nl >= 0 else len(m)
    w = cols + 1
    n = len(m)
    rows = (n + 1) // w
    s = m.find(b"S")
    t = m.find(b"E")
    sr, sc = divmod(s, w)
    tr, tc = divmod(t, w)
    manhattan = abs(sr - tr) + abs(sc - tc)
    if manhattan == 1:
        return 1
    if not has_open_neighbor(m, w, rows, cols, s):
        return -1
    if not has_open_neighbor(m, w, rows, cols, t):
        return -1
    walls = m.count(35)
    thin = n > 2500 and max(rows, cols) > 24 * min(rows, cols)
    if thin or (n > 6000 and walls * 100 > n * 43):
        # Perfect mazes, serpentines and dense walls: the frontier stays
        # narrow and the path runs to tens of thousands of levels, so
        # per-cell BFS beats whole-grid bit operations. A wide frontier
        # at level 64 (looped maze) restarts as bidirectional.
        probe = n > 30000 and manhattan > 200 and walls * 100 <= n * 52
        ans = solve_cell(m, w, s, probe)
        if ans is None:
            ans = solve_bidir(m, w, s, t)
        return ans
    ans = solve_bitset(m, w, s, t, manhattan)
    if ans is None:
        probe = n > 30000 and manhattan > 200 and walls * 100 <= n * 52
        ans = solve_cell(m, w, s, probe)
        if ans is None:
            ans = solve_bidir(m, w, s, t)
    return ans


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(m.rstrip(b"\n"))) for m in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
