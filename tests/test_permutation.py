"""permutation.pyのテストコード"""

import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from permutation import (
    distinct_permutations,
    next_permutation,
    permutation_at,
    permutation_rank,
    prev_permutation,
)


class TestNextPermutation(unittest.TestCase):
    def test_steps_to_next(self):
        arr = [1, 2, 3]
        self.assertTrue(next_permutation(arr))
        self.assertEqual(arr, [1, 3, 2])

    def test_wraps_at_last(self):
        arr = [3, 2, 1]
        self.assertFalse(next_permutation(arr))
        self.assertEqual(arr, [1, 2, 3])

    def test_enumerates_all_in_lexicographic_order(self):
        arr = [0, 1, 2, 3]
        found = []
        while True:
            found.append(tuple(arr))
            if not next_permutation(arr):
                break
        self.assertEqual(found, sorted(itertools.permutations([0, 1, 2, 3])))

    def test_with_duplicates(self):
        arr = [0, 1, 1]
        found = []
        while True:
            found.append(tuple(arr))
            if not next_permutation(arr):
                break
        self.assertEqual(found, sorted(set(itertools.permutations([0, 1, 1]))))

    def test_empty_and_single(self):
        self.assertFalse(next_permutation([]))
        self.assertFalse(next_permutation([5]))


class TestPrevPermutation(unittest.TestCase):
    def test_steps_to_prev(self):
        arr = [1, 3, 2]
        self.assertTrue(prev_permutation(arr))
        self.assertEqual(arr, [1, 2, 3])

    def test_wraps_at_first(self):
        arr = [1, 2, 3]
        self.assertFalse(prev_permutation(arr))
        self.assertEqual(arr, [3, 2, 1])

    def test_is_inverse_of_next_permutation(self):
        for perm in itertools.permutations([0, 1, 2, 3]):
            arr = list(perm)
            if next_permutation(arr):
                self.assertTrue(prev_permutation(arr))
                self.assertEqual(arr, list(perm))


class TestDistinctPermutations(unittest.TestCase):
    def test_example(self):
        self.assertEqual(
            list(distinct_permutations([1, 0, 1])), [(0, 1, 1), (1, 0, 1), (1, 1, 0)]
        )

    def test_matches_itertools_without_duplicates(self):
        self.assertEqual(
            list(distinct_permutations([2, 0, 1, 3])),
            sorted(itertools.permutations([0, 1, 2, 3])),
        )

    def test_with_duplicates(self):
        base = [2, 0, 0, 1, 1]
        self.assertEqual(
            list(distinct_permutations(base)), sorted(set(itertools.permutations(base)))
        )

    def test_reverse(self):
        base = [0, 1, 1, 2]
        self.assertEqual(
            list(distinct_permutations(base, reverse=True)),
            sorted(set(itertools.permutations(base)), reverse=True),
        )

    def test_does_not_change_input(self):
        base = [2, 1, 0]
        list(distinct_permutations(base))
        self.assertEqual(base, [2, 1, 0])

    def test_empty(self):
        self.assertEqual(list(distinct_permutations([])), [()])


class TestPermutationRank(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(permutation_rank([2, 0, 1]), 4)
        self.assertEqual(permutation_rank([1, 1, 0]), 2)
        self.assertEqual(permutation_rank([]), 0)

    def test_matches_enumeration(self):
        for n in range(1, 6):
            for i, perm in enumerate(sorted(itertools.permutations(range(n)))):
                self.assertEqual(permutation_rank(list(perm)), i)

    def test_with_duplicates(self):
        base = [0, 0, 1, 1, 2]
        for i, perm in enumerate(sorted(set(itertools.permutations(base)))):
            self.assertEqual(permutation_rank(list(perm)), i)

    def test_works_for_strings(self):
        self.assertEqual(permutation_rank(["a", "c", "b"]), 1)


class TestPermutationAt(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(permutation_at([0, 1, 2], 4), [2, 0, 1])
        self.assertEqual(permutation_at([0, 1, 1], 2), [1, 1, 0])
        self.assertEqual(permutation_at([], 0), [])

    def test_is_inverse_of_rank(self):
        base = [0, 0, 1, 2]
        for i, perm in enumerate(sorted(set(itertools.permutations(base)))):
            self.assertEqual(permutation_at(base, i), list(perm))
            self.assertEqual(permutation_rank(permutation_at(base, i)), i)

    def test_ignores_order_of_input(self):
        self.assertEqual(permutation_at([2, 0, 1], 0), [0, 1, 2])

    def test_out_of_range(self):
        with self.assertRaises(IndexError):
            permutation_at([0, 1, 2], 6)
        with self.assertRaises(IndexError):
            permutation_at([0, 1, 2], -1)


if __name__ == "__main__":
    unittest.main()
