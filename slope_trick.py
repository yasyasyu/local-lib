import heapq
from math import inf


class SlopeTrick:
    """区分線形な凸関数f(x)を、傾きが変わる点の集まりとして持つ（Slope Trick）。

    傾きが1ずつ変わる点（折れ点）を、最小値を取る区間の左側と右側の2つのヒープに分けて持つ。
    「abs(x - a) を足す」「左から累積minを取る」「平行移動する」などを ならしO(log N) で行い、
    最小値をO(1)で取れる。DPの表 ``dp[x]`` が x について凸なとき、表の代わりに使う。

    使い方::

        # 数列Aを広義単調増加にするために、各項を ±1 する回数の最小値
        f = SlopeTrick()           # f(x) = 0
        for a in A:
            f.clear_right()        # f(x) <- min_{y <= x} f(y)（前の項は x 以下）
            f.add_abs(a)           # f(x) += |x - a|（この項を x にするコスト）
        print(f.min())

        f = SlopeTrick()
        f.add_abs(3)
        f.add_abs(7)
        f.min()                    # 4
        f.argmin_range()           # (3, 7)（最小値を取るxの区間）
        f.evaluate(10)             # 10（= |10 - 3| + |10 - 7|）

    以下のnは折れ点の個数。

    https://github.com/yasyasyu/local-lib/blob/master/slope_trick.py
    """

    def __init__(self) -> None:
        """f(x) = 0 を作る。O(1)"""
        self.min_value = 0
        # 最小値を取る区間より左の折れ点（符号を反転して最大ヒープにする）と、右の折れ点
        self.left_heap: list[int] = []
        self.right_heap: list[int] = []
        # 平行移動を遅延して持つ（実際の折れ点 = ヒープの値 + これ）
        self.left_add = 0
        self.right_add = 0

    def _left_top(self) -> float:
        return -self.left_heap[0] + self.left_add if self.left_heap else -inf

    def _right_top(self) -> float:
        return self.right_heap[0] + self.right_add if self.right_heap else inf

    def _push_left(self, a: int) -> None:
        heapq.heappush(self.left_heap, -(a - self.left_add))

    def _push_right(self, a: int) -> None:
        heapq.heappush(self.right_heap, a - self.right_add)

    def _pop_left(self) -> int:
        return -heapq.heappop(self.left_heap) + self.left_add

    def _pop_right(self) -> int:
        return heapq.heappop(self.right_heap) + self.right_add

    def min(self) -> int:
        """fの最小値を返す。O(1)

        :return: 最小値
        :rtype: int
        """
        return self.min_value

    def argmin_range(self) -> tuple[float, float]:
        """fが最小値を取るxの区間[l, r]を返す。O(1)

        端が無限に続くときは -inf ・ inf を返す。

        :return: (l, r)
        :rtype: tuple[float, float]
        """
        return (self._left_top(), self._right_top())

    def add_constant(self, a: int) -> None:
        """f(x) += a とする。O(1)

        :param a: 足す定数
        """
        self.min_value += a

    def add_x_minus_a(self, a: int) -> None:
        """f(x) += max(0, x - a) とする。ならしO(log n)

        :param a: 折れ点の位置
        """
        self.min_value += max(0, self._left_top() - a)
        self._push_left(a)
        self._push_right(self._pop_left())

    def add_a_minus_x(self, a: int) -> None:
        """f(x) += max(0, a - x) とする。ならしO(log n)

        :param a: 折れ点の位置
        """
        self.min_value += max(0, a - self._right_top())
        self._push_right(a)
        self._push_left(self._pop_right())

    def add_abs(self, a: int) -> None:
        """f(x) += abs(x - a) とする。ならしO(log n)

        :param a: 折れ点の位置
        """
        self.add_x_minus_a(a)
        self.add_a_minus_x(a)

    def clear_right(self) -> None:
        """f(x) <- min_{y <= x} f(y) とする（左からの累積min。右側が平らになる）。O(1)"""
        self.right_heap.clear()

    def clear_left(self) -> None:
        """f(x) <- min_{y >= x} f(y) とする（右からの累積min。左側が平らになる）。O(1)"""
        self.left_heap.clear()

    def shift(self, a: int, b: int) -> None:
        """f(x) <- min_{x - b <= y <= x - a} f(y) とする（a <= b）。O(1)

        「前の値から a 以上 b 以下だけ増やせる」という遷移に当たる。
        最小値を取る区間の左端は a、右端は b だけ動く。

        :param a: 移動量の下限
        :param b: 移動量の上限
        """
        assert a <= b
        self.left_add += a
        self.right_add += b

    def translate(self, a: int) -> None:
        """f(x) <- f(x - a) とする（グラフを右にaだけ平行移動する）。O(1)

        :param a: 移動量
        """
        self.left_add += a
        self.right_add += a

    def evaluate(self, x: int) -> int:
        """f(x)を返す。O(n)

        :param x: 求める位置
        :return: f(x)
        :rtype: int
        """
        result = self.min_value
        for value in self.left_heap:
            result += max(0, -value + self.left_add - x)
        for value in self.right_heap:
            result += max(0, x - (value + self.right_add))
        return result
