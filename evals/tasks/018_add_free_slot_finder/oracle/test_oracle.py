import random
import unittest
from calendar_app.slots import free_slots


class Held(unittest.TestCase):
    def test_against_brute_force(self):
        rng = random.Random(3)
        for _ in range(400):
            busy = [(s, s + rng.randrange(1, 6)) for s in (rng.randrange(-5, 25) for _ in range(rng.randrange(6)))]
            low, high, size = 0, 20, rng.randrange(1, 4)
            free = [t for t in range(low, high) if not any(a <= t < b for a, b in busy)]
            runs = []
            for t in free:
                if runs and runs[-1][1] == t:
                    runs[-1][1] = t + 1
                else:
                    runs.append([t, t + 1])
            self.assertEqual(free_slots(busy, low, high, size), [tuple(r) for r in runs if r[1] - r[0] >= size])

    def test_fully_busy(self):
        self.assertEqual(free_slots([(0, 50)], 5, 9), [])
