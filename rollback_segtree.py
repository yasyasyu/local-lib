from typing import Any, Callable

from atcoder.segtree import SegTree


class RollbackSegTree:
    """rollback（undo）可能なセグメント木（1点更新・区間集約）

    ``atcoder.segtree.SegTree`` に、変更の履歴と巻き戻しを足したもの。
    「各 i について、i に関係する点だけを一時的に変えて全体を集約し、元に戻す」
    という処理に使う。変える点の個数の合計を K とすると、全体で O((N + K) log N)。

    使い方::

        seg = RollbackSegTree(max, -1, [3, 1, 4, 1, 5])
        state = seg.snapshot()
        seg.set(4, 0)
        seg.set(1, 9)
        seg.all_prod()      # 9
        seg.rollback(state)
        seg.all_prod()      # 5

        seg.set(0, 7)
        seg.undo()          # 直前のsetを1回分だけ元に戻す
        seg.get(0)          # 3

        # 「i だけを変えた場合」の答えを i ごとに求める
        # changes[i] は、i を変えたときに値が変わる点 (p, x) のリスト
        for i in range(N):
            state = seg.snapshot()
            for p, x in changes[i]:
                seg.set(p, x)
            answer[i] = seg.all_prod()
            seg.rollback(state)

    https://github.com/yasyasyu/local-lib/blob/master/rollback_segtree.py
    """

    def __init__(
        self, op: Callable[[Any, Any], Any], e: Any, v: int | list[Any]
    ) -> None:
        """``SegTree(op, e, v)`` と同じ引数で構築する。O(N)

        :param op: 2つの値を結合する関数（結合律を満たす）
        :param e: ``op`` の単位元
        :param v: 初期配列。整数なら、その長さで全要素を ``e`` にする
        """
        self.segtree = SegTree(op, e, v)
        # history[k]: k 回目の set で書き換えた位置と、書き換える前の値
        self.history: list[tuple[int, Any]] = []

    def set(self, p: int, x: Any) -> None:
        """p 番目の値を x にする。O(log N)"""
        self.history.append((p, self.segtree.get(p)))
        self.segtree.set(p, x)

    def get(self, p: int) -> Any:
        """p 番目の値を返す。O(1)"""
        return self.segtree.get(p)

    def prod(self, left: int, right: int) -> Any:
        """区間 [left, right) の集約値を返す。O(log N)"""
        return self.segtree.prod(left, right)

    def all_prod(self) -> Any:
        """全体の集約値を返す。O(1)"""
        return self.segtree.all_prod()

    def max_right(self, left: int, f: Callable[[Any], bool]) -> int:
        """``f(prod(left, r))`` が True になる最大の r を返す。O(log N)"""
        return self.segtree.max_right(left, f)

    def min_left(self, right: int, f: Callable[[Any], bool]) -> int:
        """``f(prod(l, right))`` が True になる最小の l を返す。O(log N)"""
        return self.segtree.min_left(right, f)

    def snapshot(self) -> int:
        """現在の状態を表すスナップショットを返す（ ``rollback()`` に渡す）。O(1)"""
        return len(self.history)

    def undo(self) -> None:
        """直前の set を1回分元に戻す。O(log N)"""
        if not self.history:
            return

        p, x = self.history.pop()
        self.segtree.set(p, x)

    def rollback(self, state: int) -> None:
        """``snapshot()`` で取得した状態まで巻き戻す。O(戻す set の回数 × log N)"""
        if state < 0:
            state = 0

        while len(self.history) > state:
            self.undo()
