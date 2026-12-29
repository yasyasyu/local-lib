from typing import Iterable

from .deletable_heap import DeletableHeap


class TopKSum:
    """値の追加・削除をしながら、大きい方からK個の和を保つ多重集合。

    上位K個とそれ以外を2つの ``DeletableHeap`` （deletable_heap.py）に分けて持ち、
    上位K個の和を常に計算済みにしておく。Kは途中で変えてもよい。
    ``largest=False`` にすると、小さい方からK個の和になる。

    こんなときに使う:

    - 1点を書き換えるたびに「大きい方からK個の和」を答える（書き換え = 古い値の削除 + 新しい値の追加）
    - 長さMの区間をずらしながら「小さい方からK個の和」を答える（スライド窓）
    - Kを1つずつ増やしながら、上位K個の和の変化を見る

    使い方::

        top = TopKSum(2)          # 大きい方から2個
        top.add_all([5, 1, 3])
        top.sum()                 # 8（5 + 3）
        top.discard(5)
        top.sum()                 # 4（3 + 1）
        top.set_k(1)
        top.sum()                 # 3
        top.kth()                 # 3（K番目に大きい値）

        small = TopKSum(2, largest=False)  # 小さい方から2個
        small.add_all([5, 1, 3])
        small.sum()               # 4（1 + 3）

    要素がK個未満のときは、全部の和を返す（ ``len(top) < top.k`` かどうかで区別する）。
    以下のnは要素数。

    https://github.com/yasyasyu/local-lib/blob/master/top_k_sum.py
    """

    def __init__(self, k: int, largest: bool = True) -> None:
        """空の集合を作る。O(1)

        :param k: 和を取る個数
        :param largest: True なら大きい方からK個、False なら小さい方からK個
        """
        self.k = k
        # 小さい方からK個は、符号を反転して「大きい方からK個」として扱う
        self.sign = 1 if largest else -1
        # top: 上位K個（最小ヒープ。先頭がK番目）
        # rest: それ以外（値を負にして入れた最小ヒープ = 最大ヒープ。先頭がK+1番目）
        # どちらも値は符号反転後のもの
        self.top = DeletableHeap()
        self.rest = DeletableHeap()

    def __len__(self) -> int:
        """要素数（重複込み）を返す。O(1)"""
        return len(self.top) + len(self.rest)

    def _rebalance(self) -> None:
        # 上位側をちょうど min(K, 要素数) 個にする
        while len(self.top) > self.k:
            self.rest.push(-self.top.pop())
        while len(self.top) < self.k and len(self.rest) > 0:
            self.top.push(-self.rest.pop())

    def add(self, x: int) -> None:
        """xを1個追加する。ならしO(log n)

        :param x: 追加する値
        """
        # いったん上位側に入れて、多すぎたら上位側の最小を外へ出す
        # （上位側がK個未満なのは、外側が空のときだけなので、これで正しい）
        self.top.push(x * self.sign)
        self._rebalance()

    def add_all(self, values: Iterable[int]) -> None:
        """値の列をまとめて追加する。ならしO(m log n)（mは追加する個数）

        :param values: 追加する値の列
        """
        for x in values:
            self.add(x)

    def discard(self, x: int) -> bool:
        """xを1個削除する。ならしO(log n)

        :param x: 削除する値
        :return: 削除できたかどうか（xが無ければ False）
        :rtype: bool
        """
        value = x * self.sign
        # 同じ値はどれを消しても同じなので、上位側にあれば上位側から消す
        if not self.top.discard(value) and not self.rest.discard(-value):
            return False
        self._rebalance()
        return True

    def set_k(self, k: int) -> None:
        """Kを変える。ならしO(abs(Kの変化量) log n)

        :param k: 新しいK
        """
        self.k = k
        self._rebalance()

    def sum(self) -> int:
        """上位K個の和を返す（K個未満なら全部の和）。O(1)

        :return: 上位K個の和
        :rtype: int
        """
        return self.top.sum() * self.sign

    def rest_sum(self) -> int:
        """上位K個に入らなかった残りの和を返す。O(1)

        :return: 残りの和
        :rtype: int
        """
        return -self.rest.sum() * self.sign

    def kth(self) -> int | None:
        """上位K個のうち最も順位が低い値（K番目に大きい値）を返す。O(1)

        ``largest=False`` なら、K番目に小さい値。要素が無ければ None。

        :return: K番目の値
        :rtype: int | None
        """
        if len(self.top) == 0:
            return None
        return self.top.get() * self.sign

    def count(self, x: int) -> int:
        """xの個数を返す。O(1)

        :param x: 数える値
        :return: xの個数
        :rtype: int
        """
        value = x * self.sign
        return self.top.count(value) + self.rest.count(-value)
