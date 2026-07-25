# game-of-life

**Conway's Game of Life — an engine that proves itself against numbers other people published decades ago.**

The rule is four lines of English and famously easy to get subtly wrong. So this doesn't ask to be trusted. It reproduces the *canonical constants* of the most-studied patterns, to the number:

| pattern | this engine reports | published |
|---|---|---|
| **R-pentomino** | settles at generation **1103** with **116** cells | 1103 / 116 |
| **Diehard** | vanishes completely at generation **130** | 130 |
| **Acorn** | settles at generation **5206** with **633** cells | 5206 / 633 |
| **Glider** | period 4, translates by **(1, 1)** | (1, 1) |
| **Lightweight spaceship** | period 4, translates by **(2, 0)** | (2, 0) |
| **Gosper glider gun** | 36 cells, grows without bound, one glider (**+5**) every **30** generations | period 30 |

A single mistake in the transition rule moves those numbers. They are the proof — and they run in CI on every push.

## Watch it

Standard library only, Python 3.9+. Animate a pattern right in the terminal:

```
python life.py glider 40 --animate
python life.py gosper-gun 200 --animate
python life.py --list           # all built-in patterns
python life.py acorn 5206       # just the final population + still frame
python life.py --verify         # reproduce the published constants live
```

## Use it as a library

```python
from life import from_rle, step, advance, PATTERNS, life_at_stabilisation

cells = from_rle(PATTERNS["r-pentomino"])
gen, pop = life_at_stabilisation(cells)     # -> (1103, 116)

cells = advance(from_rle(PATTERNS["glider"]), 4)   # a set of (x, y)
```

Cells are stored **sparsely** as a set of `(x, y)`, so the universe is unbounded — patterns can wander as far as they like. Patterns are given in the standard **RLE** encoding (LifeWiki's format), so you can paste in any pattern from the wild.

## What it does *not* do

- **The classic rule only** — B3/S23 (Conway's Life). No other rulestrings (HighLife, Day & Night, …).
- **Not an optimised algorithm.** This is the honest O(live cells) sparse update, not HashLife or a bitboard — it will not run a pattern of a billion cells. Memory grows with the live population.
- **No GUI**, no image export — a terminal animation and a library.
- The `life_at_stabilisation` heuristic detects a population that then holds for 60 generations; it reproduces the quoted methuselah lifespans but is not a general oscillator/spaceship classifier.

## License

MIT — see [LICENSE](LICENSE). In the same spirit as [wetter.kaipfstr.de](https://wetter.kaipfstr.de): a claim that nothing checks will eventually be false, so the numbers above are checked on every push.
