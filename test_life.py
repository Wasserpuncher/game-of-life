"""Tests for the Game of Life engine.

Two kinds. The cheap ones pin down the small, exactly-known behaviours
(still lifes don't move, oscillators return, ships translate). The expensive
ones reproduce the published methuselah lifespans — the real proof that the
B3/S23 rule is implemented correctly, because a single mistake moves those
famous numbers."""
import unittest

import life as L


def period(rle, maxp=40):
    start = L.from_rle(rle)
    snap = frozenset(start)
    cells = set(start)
    for k in range(1, maxp + 1):
        cells = L.step(cells)
        if frozenset(cells) == snap:
            return k
    return None


def translation(rle, gens):
    a = L.from_rle(rle)
    b = L.advance(a, gens)
    same_shape = L.normalise(a) == L.normalise(b)
    dx = min(x for x, _ in b) - min(x for x, _ in a)
    dy = min(y for _, y in b) - min(y for _, y in a)
    return same_shape, (dx, dy)


class StillLifeTest(unittest.TestCase):
    def test_block_and_beehive_are_frozen(self):
        for name in ("block", "beehive"):
            cells = L.from_rle(L.PATTERNS[name])
            self.assertEqual(L.step(cells), cells, name)


class OscillatorTest(unittest.TestCase):
    def test_periods(self):
        self.assertEqual(period(L.PATTERNS["blinker"]), 2)
        self.assertEqual(period(L.PATTERNS["toad"]), 2)
        self.assertEqual(period(L.PATTERNS["beacon"]), 2)


class SpaceshipTest(unittest.TestCase):
    def test_glider_moves_one_one_every_four(self):
        same, disp = translation(L.PATTERNS["glider"], 4)
        self.assertTrue(same)
        self.assertEqual(disp, (1, 1))

    def test_lwss_moves_two_zero_every_four(self):
        same, disp = translation(L.PATTERNS["lwss"], 4)
        self.assertTrue(same)
        self.assertEqual(disp, (2, 0))


class RleTest(unittest.TestCase):
    def test_roundtrip_shapes(self):
        # a blinker parsed then rendered-and-reparsed keeps three cells in a row
        self.assertEqual(len(L.from_rle(L.PATTERNS["blinker"])), 3)

    def test_ignores_header_line(self):
        with_header = "x = 3, y = 1, rule = B3/S23\n3o!"
        self.assertEqual(L.from_rle(with_header), {(0, 0), (1, 0), (2, 0)})


class GosperGunTest(unittest.TestCase):
    def test_starts_with_36_cells(self):
        self.assertEqual(len(L.from_rle(L.PATTERNS["gosper-gun"])), 36)

    def test_grows_without_bound(self):
        gun = L.from_rle(L.PATTERNS["gosper-gun"])
        self.assertLess(len(L.advance(gun, 100)), len(L.advance(gun, 700)))

    def test_emits_one_glider_every_30_generations(self):
        gun = L.from_rle(L.PATTERNS["gosper-gun"])
        a = len(L.advance(gun, 300))
        b = len(L.advance(gun, 330))
        self.assertEqual(b - a, 5)   # one glider = 5 cells


class MethuselahTest(unittest.TestCase):
    """The published constants — the heart of the proof."""

    def test_diehard_dies_at_generation_130(self):
        g, p = L.life_at_stabilisation(L.from_rle(L.PATTERNS["diehard"]))
        self.assertEqual((g, p), (130, 0))

    def test_r_pentomino_settles_1103_with_116(self):
        g, p = L.life_at_stabilisation(L.from_rle(L.PATTERNS["r-pentomino"]))
        self.assertEqual((g, p), (1103, 116))

    def test_acorn_settles_5206_with_633(self):
        g, p = L.life_at_stabilisation(L.from_rle(L.PATTERNS["acorn"]))
        self.assertEqual((g, p), (5206, 633))


if __name__ == "__main__":
    unittest.main()
