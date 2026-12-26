from bisect import bisect_left
from typing import Any, Iterable

from atcoder.fenwicktree import FenwickTree


class FenwickTree2D:
    """2次元Fenwick Tree（BIT）。点更新・矩形和取得をO(log H log W)で処理する。

    内部では「行方向の外側BITの各ノードが、列方向の`atcoder.fenwicktree.FenwickTree`を
    1つ持つ」構成にして、列方向の1次元BITロジックは全てac-library-pythonに任せている。

    使い方::

        bit = FenwickTree2D(5, 5)
        bit.add(1, 2, 3)     # (1, 2) に3を加算
        bit.add(3, 3, 4)     # (3, 3) に4を加算
        bit.sum(0, 0, 4, 4)  # 矩形[0,4)x[0,4)の和 -> 7
        bit.sum(0, 0, 2, 3)  # 矩形[0,2)x[0,3)の和 -> 3

    https://github.com/yasyasyu/local-lib/blob/master/fenwick_tree_2d.py
    """

    def __init__(self, h: int, w: int) -> None:
        """H×Wの0で初期化する。O(HW)"""
        self.h = h
        self.w = w
        # tree[i]: 行方向の外側BITのノードiが担当する行の集合について、列方向を管理するBIT
        self.tree = [FenwickTree(w) for _ in range(h + 1)]

    def add(self, x: int, y: int, val: int) -> None:
        """座標(x, y)にvalを加算する。O(log H log W)"""
        i = x + 1
        while i <= self.h:
            self.tree[i].add(y, val)
            i += i & (-i)

    def _prefix_sum(self, x: int, y: int) -> int:
        """半開矩形[0, x) x [0, y)の和を返す。O(log H log W)"""
        s = 0
        i = x
        while i > 0:
            s += self.tree[i].sum(0, y)
            i -= i & (-i)
        return s

    def sum(self, x1: int, y1: int, x2: int, y2: int) -> int:
        """半開矩形[x1, x2) x [y1, y2)の和を返す。O(log H log W)"""
        return (
            self._prefix_sum(x2, y2)
            - self._prefix_sum(x1, y2)
            - self._prefix_sum(x2, y1)
            + self._prefix_sum(x1, y1)
        )


class SparseFenwickTree2D:
    """座標が疎な2次元Fenwick Tree。更新する点を先に全部渡しておく（オフライン）。

    座標の値域が広い（10^9 など）ときや、H×Wが大きすぎて ``FenwickTree2D`` が
    メモリに乗らないとき用。更新する点をあらかじめ登録し、必要なところだけを作るので、
    点の個数をNとして空間・構築ともにO(N log N)、更新・取得はO((log N)^2)。
    座標は整数でなくても、大小比較できれば何でもよい。

    使い方::

        bit = SparseFenwickTree2D([(0, 0), (10**9, 5), (3, 10**9)])  # 更新する点
        bit.add(10**9, 5, 3)            # 登録した点にのみ加算できる
        bit.add(3, 10**9, 4)
        bit.sum(0, 0, 10**18, 10**18)   # 矩形[0,10^18)x[0,10^18)の和 -> 7
        bit.sum(0, 0, 10**9, 10**18)    # xが10^9未満の分だけ -> 4

    取得の矩形は、登録していない座標で区切ってもよい（半開区間）。

    https://github.com/yasyasyu/local-lib/blob/master/fenwick_tree_2d.py
    """

    def __init__(self, points: Iterable[tuple[Any, Any]]) -> None:
        """更新する可能性のある点(x, y)を全て渡して構築する。O(N log N)

        :param points: 更新する点 ``(x, y)`` の列（重複していてもよい）
        """
        points = list(points)
        self.xs = sorted({x for x, _ in points})
        n = len(self.xs)
        # ys[i]: 行方向の外側BITのノードiが担当するyの一覧（昇順・重複なし）
        ys: list[list[Any]] = [[] for _ in range(n + 1)]
        for x, y in points:
            i = bisect_left(self.xs, x) + 1
            while i <= n:
                ys[i].append(y)
                i += i & (-i)
        self.ys = [sorted(set(a)) for a in ys]
        self.tree = [FenwickTree(len(a)) for a in self.ys]

    def add(self, x: int, y: int, val: int) -> None:
        """座標(x, y)にvalを加算する。構築時に渡した点でなければならない。O((log N)^2)"""
        n = len(self.xs)
        i = bisect_left(self.xs, x) + 1
        while i <= n:
            j = bisect_left(self.ys[i], y)
            self.tree[i].add(j, val)
            i += i & (-i)

    def _prefix_sum(self, x: int, y: int) -> int:
        """半開矩形[-inf, x) x [-inf, y)の和を返す。O((log N)^2)"""
        s = 0
        i = bisect_left(self.xs, x)
        while i > 0:
            s += self.tree[i].sum(0, bisect_left(self.ys[i], y))
            i -= i & (-i)
        return s

    def sum(self, x1: int, y1: int, x2: int, y2: int) -> int:
        """半開矩形[x1, x2) x [y1, y2)の和を返す。O((log N)^2)"""
        return (
            self._prefix_sum(x2, y2)
            - self._prefix_sum(x1, y2)
            - self._prefix_sum(x2, y1)
            + self._prefix_sum(x1, y1)
        )
