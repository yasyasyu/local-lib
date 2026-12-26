"""top2.pyのテストコード"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from atcoder.lazysegtree import LazySegTree
from atcoder.segtree import SegTree

from top2 import Top2


class TestTop2(unittest.TestCase):
    def test_keeps_two_largest(self):
        top = Top2()
        top.add_all([(5, "a"), (3, "b"), (4, "c")])
        self.assertEqual(top.items(), [(5, "a"), (4, "c")])

    def test_same_key_is_merged_to_max(self):
        top = Top2()
        top.add_all([(5, "a"), (3, "b"), (9, "a")])
        self.assertEqual(top.items(), [(9, "a"), (3, "b")])

    def test_same_key_update_can_overtake_first(self):
        top = Top2()
        top.add_all([(5, "a"), (3, "b"), (7, "b")])
        self.assertEqual(top.items(), [(7, "b"), (5, "a")])

    def test_max_excluding(self):
        top = Top2()
        top.add_all([(5, "a"), (3, "b"), (9, "a")])
        self.assertEqual(top.max_excluding("a"), 3)
        self.assertEqual(top.max_excluding("b"), 9)
        self.assertEqual(top.max_excluding("c"), 9)

    def test_empty(self):
        top = Top2()
        self.assertEqual(top.items(), [])
        self.assertIsNone(top.max_excluding("a"))
        self.assertEqual(top.max_excluding("a", -1), -1)

    def test_single_element(self):
        top = Top2(5, "a")
        self.assertEqual(top.items(), [(5, "a")])
        self.assertIsNone(top.max_excluding("a"))
        self.assertEqual(top.max_excluding("a", 0), 0)
        self.assertEqual(top.max_excluding("b"), 5)

    def test_merge_does_not_change_sources(self):
        left = Top2(5, "a")
        right = Top2(7, "b")
        merged = left.merge(right)
        self.assertEqual(merged.items(), [(7, "b"), (5, "a")])
        self.assertEqual(left.items(), [(5, "a")])
        self.assertEqual(right.items(), [(7, "b")])

    def test_merge_with_empty(self):
        top = Top2(5, "a")
        self.assertEqual(Top2.op(Top2(), top).items(), [(5, "a")])
        self.assertEqual(Top2.op(top, Top2()).items(), [(5, "a")])

    def test_matches_brute_force_randomized(self):
        random.seed(0)
        keys = "abc"
        for _ in range(300):
            data = [(random.randint(0, 9), random.choice(keys)) for _ in range(random.randint(0, 8))]
            top = Top2()
            top.add_all(data)
            for key in "abcd":
                expected = max((v for v, k in data if k != key), default=None)
                self.assertEqual(top.max_excluding(key), expected, (data, key))

            cut = random.randint(0, len(data))
            left, right = Top2(), Top2()
            left.add_all(data[:cut])
            right.add_all(data[cut:])
            merged = Top2.op(left, right)
            self.assertEqual(merged.items(), top.items(), (data, cut))


def brute_max_excluding(values, keys, left, right, key):
    return max((values[i] for i in range(left, right) if keys[i] != key), default=None)


class TestTop2OnSegTree(unittest.TestCase):
    """USAGE_SegTree.md と docstring に書いた使い方の確認"""

    def test_segtree(self):
        random.seed(1)
        n = 30
        values = [random.randint(-20, 20) for _ in range(n)]
        keys = [random.randint(0, 3) for _ in range(n)]
        seg = SegTree(Top2.op, Top2(), [Top2(v, k) for v, k in zip(values, keys)])
        for _ in range(500):
            if random.random() < 0.4:
                i = random.randrange(n)
                values[i] = random.randint(-20, 20)
                keys[i] = random.randint(0, 3)
                seg.set(i, Top2(values[i], keys[i]))
            left = random.randint(0, n)
            right = random.randint(left, n)
            top = seg.prod(left, right)
            for key in range(5):
                self.assertEqual(
                    top.max_excluding(key),
                    brute_max_excluding(values, keys, left, right, key),
                )

    def test_merge_with_extra_value_does_not_change_tree(self):
        seg = LazySegTree(
            Top2.op, Top2(), lambda f, x: x, lambda f, g: 0, 0, [Top2(1, "a"), Top2(2, "b")]
        )
        for left, right in [(0, 2), (0, 0)]:
            extended = seg.prod(left, right).merge(Top2(100, "c"))
            self.assertEqual(extended.value1, 100)
        extended = seg.all_prod().merge(Top2(100, "c"))
        self.assertEqual(seg.prod(0, 2).items(), [(2, "b"), (1, "a")])
        self.assertEqual(seg.all_prod().items(), [(2, "b"), (1, "a")])
        self.assertEqual(seg.prod(0, 0).items(), [])

    def test_lazy_segtree_range_add(self):
        def mapping(f, x):
            if f == 0 or x.value1 is None:
                return x
            if x.value2 is None:
                return Top2(x.value1 + f, x.key1)
            return Top2(x.value1 + f, x.key1, x.value2 + f, x.key2)

        random.seed(2)
        n = 30
        values = [random.randint(-20, 20) for _ in range(n)]
        keys = [random.randint(0, 3) for _ in range(n)]
        seg = LazySegTree(
            Top2.op, Top2(), mapping, lambda f, g: f + g, 0,
            [Top2(v, k) for v, k in zip(values, keys)],
        )
        for _ in range(500):
            left = random.randint(0, n)
            right = random.randint(left, n)
            if random.random() < 0.5:
                c = random.randint(-10, 10)
                seg.apply(left, right, c)
                for i in range(left, right):
                    values[i] += c
            else:
                top = seg.prod(left, right)
                for key in range(5):
                    self.assertEqual(
                        top.max_excluding(key),
                        brute_max_excluding(values, keys, left, right, key),
                    )

    def test_lazy_segtree_affine(self):
        def mapping(f, x):
            a, b = f
            if x.value1 is None:
                return x
            if x.value2 is None:
                return Top2(a * x.value1 + b, x.key1)
            return Top2(a * x.value1 + b, x.key1, a * x.value2 + b, x.key2)

        def composition(f, g):
            a1, b1 = f
            a2, b2 = g
            return (a1 * a2, a1 * b2 + b1)

        random.seed(3)
        n = 30
        values = [random.randint(-20, 20) for _ in range(n)]
        keys = [random.randint(0, 3) for _ in range(n)]
        seg = LazySegTree(
            Top2.op, Top2(), mapping, composition, (1, 0),
            [Top2(v, k) for v, k in zip(values, keys)],
        )
        for _ in range(500):
            left = random.randint(0, n)
            right = random.randint(left, n)
            if random.random() < 0.5:
                # 加算・代入・0以上の数を掛ける、を混ぜる
                a = random.choice([0, 1, 1, 2])
                b = random.randint(-10, 10)
                seg.apply(left, right, (a, b))
                for i in range(left, right):
                    values[i] = a * values[i] + b
            else:
                top = seg.prod(left, right)
                for key in range(5):
                    self.assertEqual(
                        top.max_excluding(key),
                        brute_max_excluding(values, keys, left, right, key),
                    )

    def test_lazy_segtree_chmax(self):
        neg_inf = -(10**18)

        def mapping(f, x):
            if x.value1 is None:
                return x
            if x.value2 is None:
                return Top2(max(x.value1, f), x.key1)
            return Top2(max(x.value1, f), x.key1, max(x.value2, f), x.key2)

        random.seed(4)
        n = 30
        values = [random.randint(-20, 20) for _ in range(n)]
        keys = [random.randint(0, 3) for _ in range(n)]
        seg = LazySegTree(
            Top2.op, Top2(), mapping, max, neg_inf,
            [Top2(v, k) for v, k in zip(values, keys)],
        )
        for _ in range(500):
            left = random.randint(0, n)
            right = random.randint(left, n)
            if random.random() < 0.5:
                c = random.randint(-20, 20)
                seg.apply(left, right, c)
                for i in range(left, right):
                    values[i] = max(values[i], c)
            else:
                top = seg.prod(left, right)
                for key in range(5):
                    self.assertEqual(
                        top.max_excluding(key),
                        brute_max_excluding(values, keys, left, right, key),
                    )


if __name__ == "__main__":
    unittest.main()
