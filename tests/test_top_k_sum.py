"""top_k_sum.pyのテストコード

top_k_sum.pyは `from .deletable_heap import DeletableHeap` という相対インポートを
使っているため、パッケージとしてインポートする必要がある。
親ディレクトリをsys.pathに追加し、フォルダ名前空間パッケージ経由で読み込む。
"""

import importlib
import random
import sys
import unittest
from pathlib import Path

_LIB_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(_LIB_DIR.parent))

TopKSum = importlib.import_module(f"{_LIB_DIR.name}.top_k_sum").TopKSum


class TestTopKSum(unittest.TestCase):
    def test_example(self):
        top = TopKSum(2)
        top.add_all([5, 1, 3])
        self.assertEqual(top.sum(), 8)
        self.assertEqual(top.rest_sum(), 1)
        top.discard(5)
        self.assertEqual(top.sum(), 4)
        top.set_k(1)
        self.assertEqual(top.sum(), 3)
        self.assertEqual(top.kth(), 3)

    def test_smallest(self):
        small = TopKSum(2, largest=False)
        small.add_all([5, 1, 3])
        self.assertEqual(small.sum(), 4)
        self.assertEqual(small.kth(), 3)

    def test_fewer_than_k(self):
        top = TopKSum(5)
        top.add_all([1, 2])
        self.assertEqual(top.sum(), 3)
        self.assertEqual(len(top), 2)

    def test_empty_and_zero_k(self):
        top = TopKSum(0)
        self.assertEqual(top.sum(), 0)
        self.assertIsNone(top.kth())
        top.add(5)
        self.assertEqual(top.sum(), 0)
        self.assertEqual(top.rest_sum(), 5)
        self.assertIsNone(top.kth())

    def test_discard_missing(self):
        top = TopKSum(1)
        top.add(3)
        self.assertFalse(top.discard(4))
        self.assertTrue(top.discard(3))
        self.assertFalse(top.discard(3))

    def test_duplicates(self):
        top = TopKSum(2)
        top.add_all([4, 4, 4])
        self.assertEqual(top.sum(), 8)
        self.assertEqual(top.count(4), 3)
        top.discard(4)
        top.discard(4)
        self.assertEqual(top.sum(), 4)
        self.assertEqual(top.rest_sum(), 0)

    def test_point_update(self):
        # 1点を書き換えるたびに上位K個の和（ABC306 E の形）
        random.seed(5)
        n, k = 10, 3
        a = [0] * n
        top = TopKSum(k)
        top.add_all(a)
        for _ in range(200):
            i = random.randrange(n)
            top.discard(a[i])
            a[i] = random.randint(0, 20)
            top.add(a[i])
            self.assertEqual(top.sum(), sum(sorted(a, reverse=True)[:k]))

    def test_matches_brute_force_randomized(self):
        random.seed(0)
        for largest in (True, False):
            for _ in range(200):
                k = random.randint(0, 6)
                top = TopKSum(k, largest)
                bag: list[int] = []
                for _ in range(60):
                    r = random.random()
                    if r < 0.45:
                        x = random.randint(-5, 5)
                        top.add(x)
                        bag.append(x)
                    elif r < 0.8:
                        x = random.randint(-5, 5)
                        removed = top.discard(x)
                        self.assertEqual(removed, x in bag)
                        if removed:
                            bag.remove(x)
                    else:
                        k = random.randint(0, 6)
                        top.set_k(k)
                    ordered = sorted(bag, reverse=largest)
                    self.assertEqual(top.sum(), sum(ordered[:k]))
                    self.assertEqual(top.rest_sum(), sum(ordered[k:]))
                    self.assertEqual(len(top), len(bag))
                    expected_kth = ordered[: k][-1] if k and ordered else None
                    self.assertEqual(top.kth(), expected_kth)


if __name__ == "__main__":
    unittest.main()
