"""rollback_segtree.pyのテストコード"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from rollback_segtree import RollbackSegTree


class TestRollbackSegTree(unittest.TestCase):
    def test_docstring_example(self):
        seg = RollbackSegTree(max, -1, [3, 1, 4, 1, 5])
        state = seg.snapshot()
        seg.set(4, 0)
        seg.set(1, 9)
        self.assertEqual(seg.all_prod(), 9)
        seg.rollback(state)
        self.assertEqual(seg.all_prod(), 5)
        seg.set(0, 7)
        seg.undo()
        self.assertEqual(seg.get(0), 3)

    def test_same_point_set_twice_rolls_back_to_original(self):
        seg = RollbackSegTree(lambda x, y: x + y, 0, [1, 2, 3])
        state = seg.snapshot()
        seg.set(1, 10)
        seg.set(1, 20)
        self.assertEqual(seg.all_prod(), 24)
        seg.undo()
        self.assertEqual(seg.get(1), 10)
        seg.rollback(state)
        self.assertEqual(seg.get(1), 2)
        self.assertEqual(seg.all_prod(), 6)

    def test_nested_snapshots(self):
        seg = RollbackSegTree(lambda x, y: x + y, 0, 4)
        seg.set(0, 1)
        outer = seg.snapshot()
        seg.set(1, 2)
        inner = seg.snapshot()
        seg.set(2, 3)
        seg.rollback(inner)
        self.assertEqual(seg.all_prod(), 3)
        seg.rollback(outer)
        self.assertEqual(seg.all_prod(), 1)

    def test_non_commutative_op(self):
        seg = RollbackSegTree(lambda x, y: x + y, "", list("abcde"))
        state = seg.snapshot()
        seg.set(2, "X")
        self.assertEqual(seg.prod(1, 4), "bXd")
        seg.rollback(state)
        self.assertEqual(seg.prod(1, 4), "bcd")

    def test_max_right_and_min_left(self):
        seg = RollbackSegTree(lambda x, y: x + y, 0, [1, 2, 3, 4])
        state = seg.snapshot()
        seg.set(1, 10)
        self.assertEqual(seg.max_right(0, lambda s: s <= 5), 1)
        seg.rollback(state)
        self.assertEqual(seg.max_right(0, lambda s: s <= 5), 2)
        self.assertEqual(seg.min_left(4, lambda s: s <= 7), 2)

    def test_random_against_list(self):
        rng = random.Random(0)
        for _ in range(200):
            n = rng.randint(1, 8)
            values = [rng.randint(-5, 5) for _ in range(n)]
            seg = RollbackSegTree(min, 10**9, values)
            states: list[tuple[int, list[int]]] = []
            for _ in range(30):
                kind = rng.randint(0, 3)
                if kind == 0:
                    p = rng.randrange(n)
                    x = rng.randint(-5, 5)
                    seg.set(p, x)
                    values[p] = x
                elif kind == 1:
                    states.append((seg.snapshot(), values[:]))
                elif kind == 2 and states:
                    state, saved = states.pop()
                    seg.rollback(state)
                    values = saved
                left = rng.randint(0, n)
                right = rng.randint(left, n)
                self.assertEqual(seg.prod(left, right), min(values[left:right], default=10**9))
                self.assertEqual(seg.all_prod(), min(values))

    def test_vote_problem(self):
        """各候補者だけが辞退したときの当選者を、全探索と比べる"""
        rng = random.Random(1)
        INF = 10**9

        def better(left, right):
            if left[0] != right[0]:
                return left if left[0] > right[0] else right
            return left if left[1] < right[1] else right

        for _ in range(200):
            n = rng.randint(2, 6)
            votes = []
            for _ in range(rng.randint(1, 8)):
                first, second = rng.sample(range(n), 2)
                votes.append((first, second))

            expected = []
            for withdrawn in range(n):
                count = [0] * n
                for first, second in votes:
                    count[second if first == withdrawn else first] += 1
                expected.append(min((c for c in range(n) if c != withdrawn), key=lambda c: (-count[c], c)))

            first_count = [0] * n
            moved = [[] for _ in range(n)]
            for first, second in votes:
                first_count[first] += 1
                moved[first].append(second)
            seg = RollbackSegTree(better, (-1, INF), [(first_count[c], c) for c in range(n)])
            actual = []
            for withdrawn in range(n):
                state = seg.snapshot()
                seg.set(withdrawn, (-1, INF))
                for second in moved[withdrawn]:
                    seg.set(second, (seg.get(second)[0] + 1, second))
                actual.append(seg.all_prod()[1])
                seg.rollback(state)
            self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
