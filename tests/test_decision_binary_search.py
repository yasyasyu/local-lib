"""decision_binary_search.pyのテストコード"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from decision_binary_search import binary_search


class TestDecidingBinarySearch(unittest.TestCase):
    def test_docstring_examples(self):
        self.assertEqual(binary_search(-1, 10, lambda x: x * x >= 10), 4)
        self.assertEqual(binary_search(10, 0, lambda x: x * x <= 10), 3)

    def test_minimum_for_every_boundary(self):
        for boundary in range(-9, 11):
            with self.subTest(boundary=boundary):
                self.assertEqual(
                    binary_search(-10, 10, lambda x: x >= boundary), boundary
                )

    def test_maximum_for_every_boundary(self):
        for boundary in range(-10, 10):
            with self.subTest(boundary=boundary):
                self.assertEqual(
                    binary_search(10, -10, lambda x: x <= boundary), boundary
                )

    def test_does_not_call_is_ok_on_initial_values(self):
        called = []

        def is_ok(x: int) -> bool:
            called.append(x)
            return x >= 1

        self.assertEqual(binary_search(0, 1, is_ok), 1)
        self.assertEqual(called, [])

        self.assertEqual(binary_search(0, 10, is_ok), 1)
        self.assertNotIn(0, called)
        self.assertNotIn(10, called)


if __name__ == "__main__":
    unittest.main()
