"""mex.pyのテストコード"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from mex import DynamicMex, mex


class TestMex(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(mex([0, 1, 3]), 2)
        self.assertEqual(mex([1, 2]), 0)
        self.assertEqual(mex([]), 0)
        self.assertEqual(mex([-1, 0]), 1)


class TestDynamicMex(unittest.TestCase):
    def test_example(self):
        dynamic_mex = DynamicMex(5, [0, 1, 3])
        self.assertEqual(dynamic_mex.mex(), 2)
        dynamic_mex.add(2)
        self.assertEqual(dynamic_mex.mex(), 4)
        dynamic_mex.discard(0)
        self.assertEqual(dynamic_mex.mex(), 0)

    def test_full(self):
        dynamic_mex = DynamicMex(3, [0, 1, 2, 3])
        self.assertEqual(dynamic_mex.mex(), 4)

    def test_ignores_out_of_range(self):
        dynamic_mex = DynamicMex(2, [0, 5, -1])
        self.assertEqual(dynamic_mex.mex(), 1)
        self.assertEqual(dynamic_mex.count(5), 0)
        self.assertTrue(dynamic_mex.discard(5))
        self.assertEqual(dynamic_mex.mex(), 1)

    def test_discard_missing(self):
        dynamic_mex = DynamicMex(3, [1])
        self.assertFalse(dynamic_mex.discard(0))
        self.assertTrue(dynamic_mex.discard(1))
        self.assertFalse(dynamic_mex.discard(1))

    def test_duplicates(self):
        dynamic_mex = DynamicMex(3, [0, 0, 1])
        dynamic_mex.discard(0)
        self.assertEqual(dynamic_mex.mex(), 2)
        dynamic_mex.discard(0)
        self.assertEqual(dynamic_mex.mex(), 0)

    def test_point_update_randomized(self):
        # 長さNの列の1点書き換え（ABC330 E の形）
        random.seed(0)
        for _ in range(300):
            n = random.randint(1, 8)
            a = [random.randint(-1, 10) for _ in range(n)]
            dynamic_mex = DynamicMex(n, a)
            self.assertEqual(dynamic_mex.mex(), mex(a))
            for _ in range(30):
                i = random.randrange(n)
                self.assertTrue(dynamic_mex.discard(a[i]))
                a[i] = random.randint(-1, 10)
                dynamic_mex.add(a[i])
                self.assertEqual(dynamic_mex.mex(), mex(a))

    def test_add_discard_randomized(self):
        random.seed(1)
        for _ in range(200):
            dynamic_mex = DynamicMex(20)
            bag: list[int] = []
            for _ in range(40):
                if random.random() < 0.6 and len(bag) < 20:
                    x = random.randint(0, 6)
                    dynamic_mex.add(x)
                    bag.append(x)
                else:
                    x = random.randint(0, 6)
                    removed = dynamic_mex.discard(x)
                    self.assertEqual(removed, x in bag)
                    if removed:
                        bag.remove(x)
                self.assertEqual(dynamic_mex.mex(), mex(bag))


if __name__ == "__main__":
    unittest.main()
