#!/usr/bin/env python3
"""Conway's Game of Life — a sparse engine whose correctness is pinned to the
famous, published pattern constants.

The rule is trivial to state and easy to get subtly wrong. So this does not ask
to be trusted: it reproduces numbers other people published decades ago — the
R-pentomino settling after 1103 generations into 116 cells, Diehard vanishing at
generation 130, the Acorn taking 5206 generations to reach 633 cells. A single
mistake in the transition rule moves those numbers. They are the proof.

Cells are stored sparsely as a set of (x, y). The universe is unbounded.
"""
from __future__ import annotations

from collections import Counter

__all__ = ["step", "advance", "from_rle", "population", "normalise",
           "life_at_stabilisation", "PATTERNS"]


def step(cells: frozenset[tuple[int, int]] | set) -> set[tuple[int, int]]:
    """One generation. B3/S23: a cell is born on exactly 3 neighbours, and
    survives on 2 or 3."""
    neigh: Counter = Counter()
    for (x, y) in cells:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    neigh[(x + dx, y + dy)] += 1
    live = set(cells)
    return {p for p, n in neigh.items() if n == 3 or (n == 2 and p in live)}


def advance(cells, generations: int) -> set:
    cells = set(cells)
    for _ in range(generations):
        cells = step(cells)
    return cells


def population(cells) -> int:
    return len(cells)


def normalise(cells) -> frozenset:
    """Translate a pattern so its bounding box starts at (0, 0) — lets you
    compare shapes regardless of where they drifted to."""
    if not cells:
        return frozenset()
    minx = min(x for x, _ in cells)
    miny = min(y for _, y in cells)
    return frozenset((x - minx, y - miny) for x, y in cells)


def from_rle(rle: str) -> set:
    """Parse the standard Life RLE encoding into a set of live cells.
    Header/comment lines (``#…`` and the ``x = …`` line) are ignored."""
    lines = []
    for line in rle.strip().splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s[0] in "xX" and "=" in s:      # the "x = .., y = .., rule = .." line
            continue
        lines.append(s)
    body = "".join(lines)
    cells: set = set()
    x = y = 0
    num = ""
    for ch in body:
        if ch.isdigit():
            num += ch
            continue
        count = int(num) if num else 1
        num = ""
        if ch == "b":
            x += count
        elif ch == "o":
            for _ in range(count):
                cells.add((x, y))
                x += 1
        elif ch == "$":
            y += count
            x = 0
        elif ch == "!":
            break
    return cells


def life_at_stabilisation(cells, cap: int = 20000):
    """Run until the *population* stops changing for a stretch, i.e. only
    still-lifes, period-preserving oscillators and escaping ships remain.
    Returns (generation, population) of the first generation whose population
    then holds for 60 more generations — matching how the classic methuselah
    lifespans are quoted. Returns (gen, 0) if the pattern dies out."""
    cells = set(cells)
    hold_needed = 60
    gen = 0
    pop = len(cells)
    stable_since = 0
    stable_pop = pop
    while gen < cap:
        if len(cells) == 0:
            return gen, 0
        gen += 1
        cells = step(cells)
        if len(cells) == stable_pop:
            if gen - stable_since >= hold_needed:
                return stable_since, stable_pop
        else:
            stable_since = gen
            stable_pop = len(cells)
    return gen, len(cells)


# Canonical patterns in RLE (bodies only). Sources: LifeWiki (conwaylife.com).
PATTERNS: dict[str, str] = {
    "block": "2o$2o!",
    "blinker": "3o!",
    "toad": "b3o$3o!",
    "beacon": "2o2b$2o2b$2b2o$2b2o!",
    "beehive": "b2o$o2bo$b2o!",
    "glider": "bo$2bo$3o!",
    "lwss": "o2bo$4bo$o3bo$b4o!",
    "r-pentomino": "b2o$2o$bo!",
    "diehard": "6bo$2o$bo3b3o!",
    "acorn": "bo$3bo$2o2b3o!",
    "gosper-gun": (
        "24bo$22bobo$12b2o6b2o12b2o$11bo3bo4b2o12b2o$2o8bo5bo3b2o$2o8bo3bob2o4b"
        "obo$10bo5bo7bo$11bo3bo$12b2o!"
    ),
}


def render(cells, pad: int = 1) -> str:
    if not cells:
        return "(empty)"
    xs = [x for x, _ in cells]
    ys = [y for _, y in cells]
    minx, maxx = min(xs) - pad, max(xs) + pad
    miny, maxy = min(ys) - pad, max(ys) + pad
    rows = []
    for y in range(miny, maxy + 1):
        rows.append("".join("█" if (x, y) in cells else "·"
                            for x in range(minx, maxx + 1)))
    return "\n".join(rows)


def _main(argv):
    import time
    if not argv or argv[0] in ("-h", "--help"):
        print("usage: python life.py <pattern> [gens] [--animate]")
        print("       python life.py --list")
        print("       python life.py --verify")
        return 0
    if argv[0] == "--list":
        print("\n".join(sorted(PATTERNS)))
        return 0
    if argv[0] == "--verify":
        return 0 if _verify() else 1
    name = argv[0]
    if name not in PATTERNS:
        print("unknown pattern; try --list")
        return 2
    gens = int(argv[1]) if len(argv) > 1 and argv[1].isdigit() else 20
    animate = "--animate" in argv
    cells = from_rle(PATTERNS[name])
    if animate:
        for g in range(gens + 1):
            print("\x1b[H\x1b[2J", end="")
            print(f"{name}  gen {g}  pop {len(cells)}\n")
            print(render(cells, pad=2))
            cells = step(cells)
            time.sleep(0.08)
    else:
        cells = advance(cells, gens)
        print(f"{name} after {gens} generations: population {len(cells)}")
        print(render(cells))
    return 0


def _verify() -> bool:
    ok = True

    def check(desc, cond):
        nonlocal ok
        print(("  ok   " if cond else "  FAIL ") + desc)
        ok = ok and cond

    # published methuselah lifespans
    g, p = life_at_stabilisation(from_rle(PATTERNS["r-pentomino"]))
    check(f"R-pentomino stabilises at gen {g} with {p} cells (published 1103 / 116)",
          g == 1103 and p == 116)
    g, p = life_at_stabilisation(from_rle(PATTERNS["diehard"]))
    check(f"Diehard dies at gen {g} (published 130)", p == 0 and g == 130)
    g, p = life_at_stabilisation(from_rle(PATTERNS["acorn"]))
    check(f"Acorn stabilises at gen {g} with {p} cells (published 5206 / 633)",
          g == 5206 and p == 633)
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(_main(sys.argv[1:]))
