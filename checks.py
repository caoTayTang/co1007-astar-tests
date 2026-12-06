"""Independent checks of a printed path (no reference solution needed).

check(task, input_text, output_text) raises AssertionError with a readable
message if the path is invalid, if g / h / f / pSafe do not follow the
formulas, or if the path is not optimal while h never overestimates.
"""
import heapq
import math
import re

INF = float("inf")
NODE = re.compile(r"Node: (.*?) \| f: (\S+) \| g: (\S+) \| h: (\S+)(?: \| pSafe: (\S+))?$")
DIRS = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1),
        "Up-Left": (-1, -1), "Up-Right": (-1, 1), "Down-Left": (1, -1), "Down-Right": (1, 1)}


def close(a, b):
    # printPath uses default cout precision (6 significant digits)
    return abs(a - b) <= 2e-5 * max(1.0, abs(b))


def parse_output(out):
    lines = [l.rstrip() for l in out.strip().splitlines()]
    assert lines and lines[0] == "Solution Path:", "output must start with 'Solution Path:'"
    nodes = []
    for l in lines[1:]:
        m = NODE.match(l)
        assert m, f"bad line: {l!r}"
        p = m.group(5)
        nodes.append(dict(name=m.group(1), f=float(m.group(2)), g=float(m.group(3)), h=float(m.group(4)),
                          p=None if p is None else float(p)))
    return nodes


def dijkstra(n, adj, src):
    """adj[u] = [(v, cost)]; returns dist list."""
    dist = [INF] * n
    dist[src] = 0
    pq = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, c in adj[u]:
            if d + c < dist[v] - 1e-12:
                dist[v] = d + c
                heapq.heappush(pq, (dist[v], v))
    return dist


def reverse(n, adj):
    r = [[] for _ in range(n)]
    for u in range(n):
        for v, c in adj[u]:
            r[v].append((u, c))
    return r


def check_values(nodes, gs, hs, ps=None):
    for i, (nd, g, h) in enumerate(zip(nodes, gs, hs)):
        where = f"node {i} ({nd['name']})"
        assert close(nd["g"], g), f"{where}: g = {nd['g']}, expected {g:.6g}"
        assert close(nd["h"], h), f"{where}: h = {nd['h']}, expected {h:.6g}"
        assert close(nd["f"], g + h), f"{where}: f = {nd['f']}, expected g + h = {g + h:.6g}"
        if ps is not None:
            assert nd["p"] is not None, f"{where}: pSafe missing"
            assert close(nd["p"], ps[i]), f"{where}: pSafe = {nd['p']}, expected {ps[i]:.6g}"


def check_optimal(cost, best, admissible):
    if best == INF:
        return
    if admissible:
        assert close(cost, best), f"h never overestimates here, so the path must be optimal: g = {cost:.6g}, optimum = {best:.6g}"
    else:
        assert cost >= best - 1e-6, f"path cost {cost:.6g} is below the true optimum {best:.6g}?"


# ---------------------------------------------------------------- graph tasks 1-3
def graph_check(nodes, n, adj, cost_of, hfun, s, g, ids, ps_fun=None):
    best_to_goal = dijkstra(n, reverse(n, adj), g)
    admissible = all(hfun(v) <= best_to_goal[v] + 1e-9 for v in range(n) if best_to_goal[v] < INF)
    if not nodes:
        assert best_to_goal[s] == INF, f"no path printed, but goal is reachable (optimum {best_to_goal[s]:.6g})"
        return
    path = []
    for nd in nodes:
        assert nd["name"] in ids, f"unknown node name {nd['name']!r}"
        path.append(ids[nd["name"]])
    assert path[0] == s, f"path must start at start node {s}"
    assert path[-1] == g, f"path must end at goal node {g}"
    gs, total = [0.0], 0.0
    for u, v in zip(path, path[1:]):
        c = cost_of(u, v)
        assert c is not None, f"no edge {u} -> {v}"
        total += c
        gs.append(total)
    check_values(nodes, gs, [hfun(v) for v in path], ps_fun(path) if ps_fun else None)
    check_optimal(total, best_to_goal[s], admissible)


def task1(inp, nodes):
    t = inp.split()
    s, g, n = int(t[1]), int(t[2]), int(t[3])
    W = [[float(t[4 + i * n + j]) for j in range(n)] for i in range(n)]
    deg = [sum(1 for j in range(n) if j != i and W[i][j] > 0) for i in range(n)]
    pos = [W[i][j] for i in range(n) for j in range(n) if i != j and W[i][j] > 0]
    wmin = min(pos) if pos else 0
    adj = [[(j, W[i][j] + 0.1 * deg[j]) for j in range(n) if j != i and W[i][j] > 0] for i in range(n)]
    hops = [INF] * n
    hops[g] = 0
    q = [g]
    for v in q:  # BFS on reversed edges
        for u in range(n):
            if u != v and W[u][v] > 0 and hops[u] == INF:
                hops[u] = hops[v] + 1
                q.append(u)
    cost = lambda u, v: W[u][v] + 0.1 * deg[v] if (u != v and W[u][v] > 0) else None
    graph_check(nodes, n, adj, cost, lambda v: hops[v] * wmin, s, g, {str(i): i for i in range(n)})


def heur(mode, d, dims):
    if mode == 1:
        return sum(abs(x) for x in d)
    if mode == 2:
        return math.sqrt(sum(x * x for x in d))
    return max(abs(x) for x in d)


def task2(inp, nodes):
    t = inp.split()
    s, g, mode, n = int(t[1]), int(t[2]), int(t[3]), int(t[4])
    k = 5
    C = [tuple(int(x) for x in t[k + 3 * i:k + 3 * i + 3]) for i in range(n)]
    k += 3 * n
    W = [[float(t[k + i * n + j]) for j in range(n)] for i in range(n)]
    c = lambda u, v: W[u][v] * (1 + abs(C[v][2] - C[u][2]) / 100.0) if (u != v and W[u][v] > 0) else None
    adj = [[(j, c(i, j)) for j in range(n) if c(i, j) is not None] for i in range(n)]
    h = lambda v: heur(mode, [C[v][i] - C[g][i] for i in range(3)], 3)
    graph_check(nodes, n, adj, c, h, s, g, {f"({x},{y},{z})": i for i, (x, y, z) in enumerate(C)})


def task3(inp, nodes):
    t = inp.split()
    s, g, lam, mode, n = int(t[1]), int(t[2]), float(t[3]), int(t[4]), int(t[5])
    k = 6
    C = [tuple(int(x) for x in t[k + 2 * i:k + 2 * i + 2]) for i in range(n)]
    k += 2 * n
    D = [[float(t[k + i * n + j]) for j in range(n)] for i in range(n)]
    k += n * n
    R = [[float(t[k + i * n + j]) for j in range(n)] for i in range(n)]
    c = lambda u, v: D[u][v] + lam * R[u][v] if (u != v and D[u][v] > 0) else None
    adj = [[(j, c(i, j)) for j in range(n) if c(i, j) is not None] for i in range(n)]
    h = lambda v: heur(mode, [C[v][i] - C[g][i] for i in range(2)], 2)

    def psafe(path):
        ps, p = [1.0], 1.0
        for u, v in zip(path, path[1:]):
            p *= 1 - R[u][v]
            ps.append(p)
        return ps

    graph_check(nodes, n, adj, c, h, s, g, {f"({x},{y})": i for i, (x, y) in enumerate(C)}, psafe)


# ---------------------------------------------------------------- grid tasks 4-5
def read_grid(inp):
    t = inp.split()
    m, n, sx, sy, gx, gy, mode = (int(x) for x in t[1:8])
    G = [[int(t[8 + r * n + c]) for c in range(n)] for r in range(m)]
    return m, n, (sx, sy), (gx, gy), mode, G


def grid_h(mode, a, b):
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return dx + dy if mode == 1 else max(dx, dy)


def task4(inp, nodes):
    m, n, s, g, mode, G = read_grid(inp)
    free = lambda r, c: 0 <= r < m and 0 <= c < n and G[r][c] != 1

    def step(r, c, dr, dc):
        nr, nc = r + dr, c + dc
        if not free(nr, nc):
            return None
        if dr and dc and (not free(r + dr, c) or not free(r, c + dc)):
            return None  # no corner cutting
        return (2.0 if G[nr][nc] == 2 else 1.0) * (1.5 if dr and dc else 1.0)

    N = m * n
    adj = [[] for _ in range(N)]
    for r in range(m):
        for c in range(n):
            if free(r, c):
                for dr, dc in DIRS.values():
                    w = step(r, c, dr, dc)
                    if w is not None:
                        adj[r * n + c].append(((r + dr) * n + c + dc, w))
    best = dijkstra(N, reverse(N, adj), g[0] * n + g[1])
    admissible = all(grid_h(mode, (v // n, v % n), g) <= best[v] + 1e-9 for v in range(N) if best[v] < INF)
    if s == g:
        assert not nodes, "start == goal: no move, so the list should be empty"
        return
    if not nodes:
        assert best[s[0] * n + s[1]] == INF, "no path printed, but goal is reachable"
        return
    r, c = s
    gs, hs, total = [], [], 0.0
    for nd in nodes:
        assert nd["name"] in DIRS, f"node name must be a direction, got {nd['name']!r}"
        dr, dc = DIRS[nd["name"]]
        w = step(r, c, dr, dc)
        assert w is not None, f"illegal move {nd['name']} from ({r},{c})"
        r, c = r + dr, c + dc
        total += w
        gs.append(total)
        hs.append(grid_h(mode, (r, c), g))
    assert (r, c) == g, f"moves end at ({r},{c}), not at goal {g}"
    check_values(nodes, gs, hs)
    check_optimal(total, best[s[0] * n + s[1]], admissible)


def task5(inp, nodes):
    m, n, s, g, mode, G = read_grid(inp)
    free = lambda r, c: 0 <= r < m and 0 <= c < n and G[r][c] != 1
    dl = list(DIRS.values())
    NO = 8
    S = m * n * 9
    adj = [[] for _ in range(S)]
    for r in range(m):
        for c in range(n):
            if not free(r, c):
                continue
            for din in range(9):
                for k, (dr, dc) in enumerate(dl):
                    if free(r + dr, c + dc):  # corner cutting allowed
                        w = (1.5 if dr and dc else 1.0) + (0.5 if din != NO and din != k else 0)
                        adj[(r * n + c) * 9 + din].append((((r + dr) * n + c + dc) * 9 + k, w))
    # cost-to-go from every state: reverse Dijkstra from all goal states
    radj = reverse(S + 1, adj + [[]])
    for k in range(9):
        radj[S].append(((g[0] * n + g[1]) * 9 + k, 0.0))
    best = dijkstra(S + 1, radj, S)
    cell_best = [min(best[v * 9:v * 9 + 9]) for v in range(m * n)]
    admissible = all(grid_h(mode, (v // n, v % n), g) <= cell_best[v] + 1e-9 for v in range(m * n) if cell_best[v] < INF)
    opt = best[(s[0] * n + s[1]) * 9 + NO]
    if not nodes:
        assert opt == INF, f"no path printed, but exit is reachable (optimum {opt:.6g})"
        return
    cells = []
    for nd in nodes:
        mt = re.fullmatch(r"\((-?\d+), (-?\d+)\)", nd["name"])
        assert mt, f'node name must look like "(r, c)", got {nd["name"]!r}'
        cells.append((int(mt.group(1)), int(mt.group(2))))
    assert cells[0] == s, f"path must start at start cell {s}"
    assert cells[-1] == g, f"path must end at exit cell {g}"
    gs, total, prev = [0.0], 0.0, None
    for a, b in zip(cells, cells[1:]):
        d = (b[0] - a[0], b[1] - a[1])
        assert d in dl, f"cells {a} -> {b} are not neighbours"
        assert free(*b), f"cell {b} is an obstacle"
        k = dl.index(d)
        total += (1.5 if d[0] and d[1] else 1.0) + (0.5 if prev is not None and prev != k else 0)
        prev = k
        gs.append(total)
    check_values(nodes, gs, [grid_h(mode, cl, g) for cl in cells])
    check_optimal(total, opt, admissible)


def check(task, inp, out):
    nodes = parse_output(out)
    {1: task1, 2: task2, 3: task3, 4: task4, 5: task5}[task](inp, nodes)
