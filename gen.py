"""Generate test inputs into tests/input/taskN/*.txt and tests/cases.json.

    python3 gen.py

Deterministic (fixed seed). For each task: hand-written whitebox cases first
(edge cases, decisions, tie-breaks), then random cases up to 100 per task.

Input formats (all whitespace separated):
  task 1: 1 / start goal / n / n x n weight matrix
  task 2: 2 / start goal mode / n / n lines "x y z" / n x n weight matrix
  task 3: 3 / start goal lambda mode / n / n lines "x y" / n x n dist / n x n risk
  task 4: 4 / m n sx sy gx gy mode / m x n grid (0 flat, 1 obstacle, 2 swamp)
  task 5: 5 / m n sx sy ex ey mode / m x n grid (0 empty, 1 obstacle)
"""
import json
import math
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "tests"
PER_TASK = 100
cases = []


def fmt(x):
    if isinstance(x, int):
        return str(x)
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def matrix(n, M):
    return "\n".join(" ".join(fmt(M[i][j]) for j in range(n)) for i in range(n))


def add(task, kind, desc, text):
    idx = sum(1 for c in cases if c["task"] == task) + 1
    cid = f"t{task}_{idx:03d}"
    d = OUT / "input" / f"task{task}"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{cid}.txt").write_text(text.strip() + "\n")
    cases.append({"id": cid, "task": task, "kind": kind, "desc": desc})


def empty(n, v=0.0):
    return [[v] * n for _ in range(n)]


def sym(M, u, v, w):
    M[u][v] = M[v][u] = w


# ---------------------------------------------------------------- Task 1
def t1(desc, s, g, n, edges, kind="whitebox"):
    M = empty(n)
    for u, v, w in edges:
        sym(M, u, v, w)
    add(1, kind, desc, f"1\n{s} {g}\n{n}\n{matrix(n, M)}")


def task1():
    t1("single edge", 0, 1, 2, [(0, 1, 3.5)])
    t1("start == goal", 2, 2, 4, [(0, 1, 1), (1, 2, 1), (2, 3, 1)])
    t1("goal unreachable (two components)", 0, 3, 4, [(0, 1, 1), (2, 3, 1)])
    t1("start isolated", 0, 2, 3, [(1, 2, 1)])
    t1("goal isolated", 0, 2, 3, [(0, 1, 1)])
    t1("hub example: congestion avoids hub 1", 0, 5, 9,
       [(0, 1, 1), (1, 5, 1), (0, 2, 1.2), (2, 5, 1.2)] + [(1, l, 1) for l in (3, 4, 6, 7, 8)])
    t1("same raw weight, congestion decides", 0, 3, 7,
       [(0, 1, 2), (1, 3, 2), (0, 2, 2), (2, 3, 2), (2, 4, 1), (2, 5, 1), (2, 6, 1)])
    t1("two paths, exactly equal cost (tie-break)", 0, 3, 4, [(0, 1, 2), (1, 3, 2), (0, 2, 2), (2, 3, 2)])
    t1("w_min < 1: h must scale by w_min", 0, 4, 5, [(i, i + 1, 0.2) for i in range(4)] + [(0, 4, 5)])
    t1("fewest edges is not cheapest", 0, 3, 5, [(0, 3, 10), (0, 1, 1), (1, 2, 1), (2, 4, 1), (4, 3, 1)])
    t1("chain over all 100 nodes", 0, 99, 100, [(i, i + 1, 1 + (i % 3) * 0.5) for i in range(99)])
    t1("from node 99 to node 0", 99, 0, 100, [(i, i + 1, 2) for i in range(99)] + [(0, 50, 60), (50, 99, 60)])
    t1("complete graph K8", 0, 7, 8, [(u, v, 1 + ((u * 7 + v * 3) % 5)) for u in range(8) for v in range(u + 1, 8)])
    t1("star: leaf to leaf through centre", 1, 6, 7, [(0, l, 1 + l * 0.5) for l in range(1, 7)])
    t1("large weights", 0, 2, 3, [(0, 1, 1000), (1, 2, 2500), (0, 2, 4000)])
    t1("small decimal weights", 0, 3, 4, [(0, 1, 0.1), (1, 3, 0.1), (0, 2, 0.1), (2, 3, 0.15)])
    t1("big hub with 40 leaves vs detour", 0, 2, 45,
       [(0, 1, 1), (1, 2, 1), (0, 3, 2), (3, 4, 2), (4, 2, 2)] + [(1, l, 1) for l in range(5, 45)])
    lat = []
    for r in range(10):
        for c in range(10):
            v = r * 10 + c
            if c < 9: lat.append((v, v + 1, 1 + ((r + c) % 3) * 0.5))
            if r < 9: lat.append((v, v + 10, 1 + ((r * c) % 4) * 0.5))
    t1("10x10 lattice corner to corner", 0, 99, 100, lat)
    t1("ladder with many equal-cost paths", 0, 9, 10,
       [(i, i + 2, 1) for i in range(8)] + [(i, i + 1, 1) for i in range(0, 10, 2)])
    t1("cycle: both directions around", 0, 4, 8, [(i, (i + 1) % 8, 1 + (i == 2) * 3) for i in range(8)])
    rng = random.Random(101)
    while sum(1 for c in cases if c["task"] == 1) < PER_TASK:
        n = rng.choice([2, 3, 5, 8, 12, 20, 35, 50, 75, 100])
        p = rng.choice([0.05, 0.1, 0.2, 0.4, 0.8]) if n <= 20 else rng.choice([0.03, 0.06, 0.12, 0.25])
        edges = [(u, v, round(rng.choice([rng.uniform(0.1, 1), rng.uniform(1, 20)]), 1) or 0.1)
                 for u in range(n) for v in range(u + 1, n) if rng.random() < p]
        s, g = rng.randrange(n), rng.randrange(n)
        t1(f"random n={n} p={p}", s, g, n, edges, "random")


# ---------------------------------------------------------------- Task 2
def t2(desc, s, g, mode, coords, edges, kind="whitebox"):
    n = len(coords)
    M = empty(n)
    for u, v, w in edges:
        sym(M, u, v, w)
    pts = "\n".join(f"{x} {y} {z}" for x, y, z in coords)
    add(2, kind, desc, f"2\n{s} {g} {mode}\n{n}\n{pts}\n{matrix(n, M)}")


def task2():
    scen = [
        ("depth example: diving route loses", 0, 3, [(0, 0, 10), (10, 0, 30), (10, 20, 10), (20, 0, 10)],
         [(0, 1, 22.4), (1, 3, 22.4), (0, 2, 25), (2, 3, 25)]),
        ("dz=50 must give factor 1.5 (no integer division)", 0, 1, [(0, 0, 0), (0, 0, 50)], [(0, 1, 50)]),
        ("same depth everywhere: pure weights", 0, 3, [(0, 0, 5), (3, 4, 5), (3, 0, 5), (6, 0, 5)],
         [(0, 1, 5), (1, 3, 5), (0, 2, 3), (2, 3, 3)]),
        ("start == goal", 1, 1, [(0, 0, 0), (1, 1, 1), (2, 2, 2)], [(0, 1, 2), (1, 2, 2)]),
        ("goal unreachable", 0, 2, [(0, 0, 0), (5, 5, 5), (9, 9, 9)], [(0, 1, 9)]),
        ("up and down cost the same", 0, 2, [(0, 0, 50), (10, 0, 80), (10, 0, 20)], [(0, 1, 40), (0, 2, 40)]),
        ("deep station only bridge", 0, 2, [(0, 0, 0), (5, 0, 99), (10, 0, 0)], [(0, 1, 100), (1, 2, 100)]),
        ("two equal routes (tie-break)", 0, 3, [(0, 0, 0), (5, 5, 0), (5, 0, 5), (10, 0, 0)],
         [(0, 1, 10), (1, 3, 10), (0, 2, 10), (2, 3, 10)]),
    ]
    for desc, s, g, coords, edges in scen:
        for mode in (1, 2, 3):
            t2(f"{desc}, mode {mode}", s, g, mode, coords, edges)
    rng = random.Random(202)
    while sum(1 for c in cases if c["task"] == 2) < PER_TASK:
        n = rng.choice([3, 6, 10, 20, 40, 60, 100])
        coords = rng.sample([(x, y, z) for x in range(0, 100, 3) for y in range(0, 100, 3) for z in range(0, 100, 7)], n)
        p = min(1, rng.choice([3, 5, 8]) / n)
        exact = rng.random() < 0.7
        edges = []
        for u in range(n):
            for v in range(u + 1, n):
                if rng.random() < p:
                    d = math.dist(coords[u], coords[v])
                    w = math.ceil(d * rng.uniform(1, 1.3) * 10) / 10 if exact else round(rng.uniform(1, 120), 1)
                    edges.append((u, v, max(w, 0.1)))
        s, g, mode = rng.randrange(n), rng.randrange(n), rng.choice([1, 2, 3])
        t2(f"random n={n} {'w>=dist' if exact else 'free w'} mode {mode}", s, g, mode, coords, edges, "random")


# ---------------------------------------------------------------- Task 3
def t3(desc, s, g, lam, mode, coords, edges, kind="whitebox"):
    n = len(coords)
    D, R = empty(n), empty(n)
    for u, v, d, r in edges:
        sym(D, u, v, d)
        sym(R, u, v, r)
    pts = "\n".join(f"{x} {y}" for x, y in coords)
    add(3, kind, desc, f"3\n{s} {g} {fmt(lam)} {mode}\n{n}\n{pts}\n{matrix(n, D)}\n{matrix(n, R)}")


def task3():
    xy = [(0, 0), (5, 0), (4, 4), (10, 0)]
    ex = [(0, 1, 5, 0.2), (1, 3, 5, 0.3), (0, 2, 6, 0.05), (2, 3, 8, 0.05)]
    for lam in (0, 1, 9.9, 10, 10.1, 20, 100):
        t3(f"risky vs safe, lambda {fmt(lam)} (crossover at 10)", 0, 3, lam, 2, xy, ex)
    for mode in (1, 3):
        for lam in (1, 20):
            t3(f"risky vs safe, lambda {lam}, mode {mode}", 0, 3, lam, mode, xy, ex)
    t3("all risks zero: pure distance", 0, 3, 50, 2, xy, [(u, v, d, 0) for u, v, d, _ in ex])
    t3("edge with risk 1 (pSafe 0), small lambda", 0, 2, 1, 2, [(0, 0), (5, 0), (10, 0), (5, 5)],
       [(0, 1, 5, 1.0), (1, 2, 5, 0), (0, 3, 8, 0), (3, 2, 8, 0)])
    t3("edge with risk 1 (pSafe 0), large lambda", 0, 2, 50, 2, [(0, 0), (5, 0), (10, 0), (5, 5)],
       [(0, 1, 5, 1.0), (1, 2, 5, 0), (0, 3, 8, 0), (3, 2, 8, 0)])
    t3("start == goal", 1, 1, 1, 2, xy, ex)
    t3("goal unreachable", 0, 2, 1, 2, [(0, 0), (3, 4), (9, 9)], [(0, 1, 5, 0.1)])
    t3("single edge", 0, 1, 2.5, 2, [(0, 0), (3, 4)], [(0, 1, 5, 0.4)])
    chain = [(i * 10, 0) for i in range(10)]
    t3("chain of 10: pSafe product", 0, 9, 1, 2, chain, [(i, i + 1, 10, 0.05 * (i % 4)) for i in range(9)])
    t3("lambda 0.5 (decimal)", 0, 3, 0.5, 2, xy, ex)
    t3("three routes, lambda 0", 0, 4, 0, 2, [(0, 0), (5, 2), (5, 0), (5, -2), (10, 0)],
       [(0, 1, 6, 0.4), (1, 4, 6, 0.4), (0, 2, 5.5, 0.6), (2, 4, 5.5, 0.6), (0, 3, 7, 0.01), (3, 4, 7, 0.01)])
    t3("three routes, lambda 5", 0, 4, 5, 2, [(0, 0), (5, 2), (5, 0), (5, -2), (10, 0)],
       [(0, 1, 6, 0.4), (1, 4, 6, 0.4), (0, 2, 5.5, 0.6), (2, 4, 5.5, 0.6), (0, 3, 7, 0.01), (3, 4, 7, 0.01)])
    rng = random.Random(303)
    while sum(1 for c in cases if c["task"] == 3) < PER_TASK:
        n = rng.choice([3, 6, 10, 20, 40, 60, 100])
        coords = rng.sample([(x, y) for x in range(100) for y in range(100)], n)
        p = min(1, rng.choice([3, 5, 8]) / n)
        exact = rng.random() < 0.7
        edges = []
        for u in range(n):
            for v in range(u + 1, n):
                if rng.random() < p:
                    d = math.dist(coords[u], coords[v])
                    dd = math.ceil(d * rng.uniform(1, 1.3) * 10) / 10 if exact else round(rng.uniform(1, 100), 1)
                    r = 0 if rng.random() < 0.15 else round(rng.uniform(0, 0.6), 2)
                    edges.append((u, v, max(dd, 0.1), r))
        lam = rng.choice([0, 0.5, 1, 2, 5, 10, 20, 50, 100])
        mode = rng.choice([1, 2, 3])
        s, g = rng.randrange(n), rng.randrange(n)
        t3(f"random n={n} {'d>=dist' if exact else 'free d'} lambda {fmt(lam)} mode {mode}", s, g, lam, mode,
           coords, edges, "random")


# ---------------------------------------------------------------- Task 4 / 5 grids
def grid_text(task, m, n, s, g, mode, grid):
    rows = "\n".join(" ".join(str(grid[r][c]) for c in range(n)) for r in range(m))
    return f"{task}\n{m} {n} {s[0]} {s[1]} {g[0]} {g[1]} {mode}\n{rows}"


def parse_art(art):
    return [[int(ch) for ch in line.split()] for line in art.strip().splitlines()]


def tg(task, desc, art, s, g, modes=(1, 2), kind="whitebox"):
    grid = parse_art(art) if isinstance(art, str) else art
    for mode in modes:
        add(task, kind, f"{desc}, mode {mode}", grid_text(task, len(grid), len(grid[0]), s, g, mode, grid))


def task4():
    tg(4, "start == goal", "0 0\n0 0", (1, 1), (1, 1), (1,))
    tg(4, "one step right", "0 0", (0, 0), (0, 1), (1,))
    tg(4, "1x6 row", "0 0 2 0 0 0", (0, 0), (0, 5), (2,))
    tg(4, "6x1 column", "0\n0\n2\n0\n0\n0", (5, 0), (0, 0), (2,))
    tg(4, "report example 4x4", "0 0 0 0\n0 1 2 0\n0 0 2 0\n1 0 0 0", (0, 0), (3, 3))
    tg(4, "corner cutting: both sides walls", "0 1\n1 0", (0, 0), (1, 1), (1,))
    tg(4, "corner cutting: one side wall", "0 1 0\n0 0 0\n0 0 0", (0, 0), (1, 1), (2,))
    tg(4, "diagonal next to swamp is allowed", "0 2\n2 0", (0, 0), (1, 1), (2,))
    tg(4, "swamp wall: through (cost 2) vs around", "0 0 0 0 0\n0 0 0 0 0\n2 2 2 2 2\n0 0 0 0 0", (0, 2), (3, 2))
    tg(4, "goal enclosed by walls", "0 0 0 0\n0 1 1 1\n0 1 0 1\n0 1 1 1", (0, 0), (2, 2), (1,))
    tg(4, "start enclosed by walls", "1 1 1 0\n1 0 1 0\n1 1 1 0\n0 0 0 0", (1, 1), (3, 3), (1,))
    tg(4, "open 20x20 diagonal", [[0] * 20 for _ in range(20)], (0, 0), (19, 19))
    tg(4, "symmetric grid, equal-cost paths (tie-break)", "0 0 0\n0 1 0\n0 0 0", (0, 0), (2, 2))
    maze = """0 1 0 0 0 0 0 0 0
0 1 0 1 1 1 1 1 0
0 1 0 1 0 0 0 1 0
0 1 0 1 0 1 0 1 0
0 0 0 1 0 1 0 0 0
1 1 1 1 0 1 1 1 1
0 0 0 0 0 1 0 0 0
0 1 1 1 1 1 0 1 0
0 0 0 0 0 0 0 1 0"""
    tg(4, "snake maze 9x9", maze, (0, 0), (8, 8))
    tg(4, "all swamp 5x5", [[2] * 5 for _ in range(5)], (0, 0), (4, 3))
    tg(4, "large open 60x60", [[0] * 60 for _ in range(60)], (3, 57), (58, 1), (2,))
    rng = random.Random(404)
    big = [[1 if rng.random() < 0.2 else (2 if rng.random() < 0.2 else 0) for _ in range(100)] for _ in range(100)]
    big[0][0] = big[99][99] = 0
    tg(4, "100x100 random terrain corner to corner", big, (0, 0), (99, 99), (2,))
    while sum(1 for c in cases if c["task"] == 4) < PER_TASK:
        m, n = rng.randint(1, 40), rng.randint(1, 40)
        po, ps = rng.choice([0, 0.1, 0.2, 0.3, 0.35]), rng.choice([0, 0.1, 0.3])
        grid = [[1 if rng.random() < po else (2 if rng.random() < ps else 0) for _ in range(n)] for _ in range(m)]
        free = [(r, c) for r in range(m) for c in range(n) if grid[r][c] != 1]
        if not free:
            continue
        s, g = rng.choice(free), rng.choice(free)
        tg(4, f"random {m}x{n} walls {po} swamp {ps}", grid, s, g, (rng.choice([1, 2]),), "random")


def task5():
    tg(5, "start == exit", "0 0\n0 0", (0, 1), (0, 1), (1,))
    tg(5, "straight line, no bend", "0 0 0 0 0 0", (0, 0), (0, 5), (1,))
    tg(5, "L-shape: one bend forced", "0 0 0 0\n1 1 1 0\n1 1 1 0\n1 1 1 0", (0, 0), (3, 3))
    tg(5, "report example 4x6", "0 0 0 0 0 0\n0 1 0 0 0 0\n0 0 0 1 0 0\n0 0 0 0 0 0", (0, 0), (3, 5))
    tg(5, "corner cutting allowed through gap", "0 1\n1 0", (0, 0), (1, 1), (1,))
    tg(5, "up then up-right counts as a bend", "1 1 0\n1 0 1\n1 0 1\n1 0 1", (3, 1), (0, 2), (1,))
    tg(5, "diagonal to other diagonal is a bend", "0 1 0\n1 0 1\n0 1 1", (0, 0), (0, 2), (1,))
    tg(5, "exit unreachable", "0 0 1 0\n0 0 1 0\n1 1 1 0", (0, 0), (0, 3), (1,))
    tg(5, "open 10x10 corner to corner", [[0] * 10 for _ in range(10)], (0, 0), (9, 9))
    tg(5, "open 10x10, not on a diagonal", [[0] * 10 for _ in range(10)], (0, 0), (9, 4))
    tg(5, "1x10 row", [[0] * 10], (0, 9), (0, 0), (2,))
    tg(5, "10x1 column", [[0] for _ in range(10)], (0, 0), (9, 0), (2,))
    spiral = """0 0 0 0 0 0 0
1 1 1 1 1 1 0
0 0 0 0 0 1 0
0 1 1 1 0 1 0
0 1 0 0 0 1 0
0 1 1 1 1 1 0
0 0 0 0 0 0 0"""
    tg(5, "spiral", spiral, (0, 0), (4, 2))
    tg(5, "two equal routes (tie-break)", "0 0 0\n0 1 0\n0 0 0", (0, 0), (2, 2))
    tg(5, "zigzag vs straight lanes", "0 0 0 0 0\n0 1 0 1 0\n0 0 0 0 0", (0, 0), (2, 4))
    tg(5, "4x25 (m*n = 100)", [[1 if (c % 6 == 3 and r != (c // 6) % 4) else 0 for c in range(25)] for r in range(4)],
       (0, 0), (3, 24), (2,))
    tg(5, "25x4 (m*n = 100)", [[1 if (r % 6 == 3 and c != (r // 6) % 4) else 0 for c in range(4)] for r in range(25)],
       (0, 0), (24, 3), (2,))
    rng = random.Random(505)
    while sum(1 for c in cases if c["task"] == 5) < PER_TASK:
        m = rng.randint(1, 20)
        n = rng.randint(1, max(1, 100 // m))
        po = rng.choice([0, 0.1, 0.2, 0.3, 0.35])
        grid = [[1 if rng.random() < po else 0 for _ in range(n)] for _ in range(m)]
        free = [(r, c) for r in range(m) for c in range(n) if grid[r][c] == 0]
        if not free:
            continue
        s, g = rng.choice(free), rng.choice(free)
        tg(5, f"random {m}x{n} walls {po}", grid, s, g, (rng.choice([1, 2]),), "random")


if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for f in (task1, task2, task3, task4, task5):
        f()
    (OUT / "cases.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False))
    for t in range(1, 6):
        wb = sum(1 for c in cases if c["task"] == t and c["kind"] == "whitebox")
        print(f"task {t}: {wb} whitebox + {PER_TASK - wb} random")
    print(f"total {len(cases)}")
