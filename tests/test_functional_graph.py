"""functional_graph.pyのテストコード"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from functional_graph import FunctionalGraph


def brute_walk(to: list[int], v: int) -> tuple[list[int], int]:
    """vから辿った頂点の列（重複なし）と、最初に2回目に来た頂点を返す"""
    seen: list[int] = []
    while v not in seen:
        seen.append(v)
        v = to[v]
    return seen, v


class TestFunctionalGraph(unittest.TestCase):
    def test_example(self):
        graph = FunctionalGraph([1, 2, 0, 0, 3, 5])
        self.assertEqual(graph.cycles, [[0, 1, 2], [5]])
        self.assertEqual(graph.distance_to_cycle, [0, 0, 0, 1, 2, 0])
        self.assertEqual(graph.entry, [0, 1, 2, 0, 0, 5])
        self.assertEqual(graph.on_cycle, [True, True, True, False, False, True])
        self.assertEqual(graph.cycle_id, [0, 0, 0, 0, 0, 1])
        self.assertEqual(graph.cycle_position, [0, 1, 2, -1, -1, 0])
        self.assertEqual(graph.reachable_count(4), 5)
        self.assertEqual(graph.kth(4, 2), 0)
        self.assertEqual(graph.kth(4, 3), 1)

    def test_self_loop(self):
        graph = FunctionalGraph([0, 0])
        self.assertEqual(graph.cycles, [[0]])
        self.assertEqual(graph.kth(1, 10**18), 0)
        self.assertEqual(graph.reachable_count(1), 2)

    def test_long_chain_without_recursion(self):
        n = 200000
        to = [i + 1 for i in range(n - 1)] + [n - 1]
        graph = FunctionalGraph(to)
        self.assertEqual(graph.distance_to_cycle[0], n - 1)
        self.assertEqual(graph.kth(0, n // 2), n // 2)
        self.assertEqual(graph.kth(0, 10**18), n - 1)

    def test_matches_brute_force_randomized(self):
        random.seed(0)
        for _ in range(500):
            n = random.randint(1, 12)
            to = [random.randrange(n) for _ in range(n)]
            graph = FunctionalGraph(to)
            for v in range(n):
                seen, first_repeated = brute_walk(to, v)
                self.assertEqual(graph.reachable_count(v), len(seen))
                self.assertEqual(graph.distance_to_cycle[v], seen.index(first_repeated))
                self.assertEqual(graph.entry[v], first_repeated)
                self.assertEqual(graph.on_cycle[v], graph.distance_to_cycle[v] == 0)
                u = v
                for k in range(30):
                    self.assertEqual(graph.kth(v, k), u, (to, v, k))
                    u = to[u]
                k = random.randint(0, 10**18)
                tail = graph.distance_to_cycle[v]
                steps = k if k < tail else tail + (k - tail) % graph.cycle_length(v)
                u = v
                for _ in range(steps):
                    u = to[u]
                self.assertEqual(graph.kth(v, k), u)
            for cycle in graph.cycles:
                for i, u in enumerate(cycle):
                    self.assertEqual(to[u], cycle[(i + 1) % len(cycle)])
                    self.assertEqual(graph.cycle_position[u], i)


if __name__ == "__main__":
    unittest.main()
