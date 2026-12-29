"""slope_trick.pyのテストコード"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from slope_trick import SlopeTrick

LARGE = 10**12


class TestSlopeTrick(unittest.TestCase):
    def test_example(self):
        f = SlopeTrick()
        f.add_abs(3)
        f.add_abs(7)
        self.assertEqual(f.min(), 4)
        self.assertEqual(f.argmin_range(), (3, 7))
        self.assertEqual(f.evaluate(10), 10)

    def test_empty(self):
        f = SlopeTrick()
        self.assertEqual(f.min(), 0)
        self.assertEqual(f.argmin_range(), (float("-inf"), float("inf")))
        self.assertEqual(f.evaluate(5), 0)

    def test_make_non_decreasing(self):
        # 数列を広義単調増加にするために各項を ±1 する回数の最小値を、DPの表と比べる
        random.seed(0)
        for _ in range(200):
            a = [random.randint(0, 10) for _ in range(random.randint(1, 7))]
            f = SlopeTrick()
            for x in a:
                f.clear_right()
                f.add_abs(x)
            dp = [0] * 11
            for x in a:
                best = LARGE
                for v in range(11):
                    best = min(best, dp[v])
                    dp[v] = best + abs(v - x)
            self.assertEqual(f.min(), min(dp), a)

    def test_matches_table_randomized(self):
        random.seed(1)
        domain = list(range(-80, 81))
        checked = range(-30, 31)
        for _ in range(300):
            f = SlopeTrick()
            table = {x: 0 for x in domain}
            for _ in range(random.randint(1, 8)):
                op = random.choice(["xa", "ax", "abs", "const", "cr", "cl", "shift", "tr"])
                a = random.randint(-10, 10)
                if op == "xa":
                    f.add_x_minus_a(a)
                    table = {x: v + max(0, x - a) for x, v in table.items()}
                elif op == "ax":
                    f.add_a_minus_x(a)
                    table = {x: v + max(0, a - x) for x, v in table.items()}
                elif op == "abs":
                    f.add_abs(a)
                    table = {x: v + abs(x - a) for x, v in table.items()}
                elif op == "const":
                    f.add_constant(a)
                    table = {x: v + a for x, v in table.items()}
                elif op == "cr":
                    f.clear_right()
                    best, new_table = LARGE, {}
                    for x in domain:
                        best = min(best, table[x])
                        new_table[x] = best
                    table = new_table
                elif op == "cl":
                    f.clear_left()
                    best, new_table = LARGE, {}
                    for x in reversed(domain):
                        best = min(best, table[x])
                        new_table[x] = best
                    table = new_table
                elif op == "shift":
                    b = a + random.randint(0, 3)
                    f.shift(a, b)
                    table = {
                        x: min(table.get(y, LARGE) for y in range(x - b, x - a + 1))
                        for x in domain
                    }
                else:
                    f.translate(a)
                    table = {x: table.get(x - a, LARGE) for x in domain}
                for x in checked:
                    self.assertEqual(f.evaluate(x), table[x], (op, x))
                self.assertEqual(f.min(), min(table[x] for x in checked))
                left, right = f.argmin_range()
                for x in checked:
                    self.assertEqual(table[x] == f.min(), left <= x <= right, (op, x))


if __name__ == "__main__":
    unittest.main()
