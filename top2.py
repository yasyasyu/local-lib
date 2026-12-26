from typing import Any, Generic, Iterable, TypeVar

V = TypeVar("V")
K = TypeVar("K")


class Top2(Generic[V, K]):
    """値と属性の組を入れて、属性が異なる上位2つだけを保持するデータ構造。

    「属性がiのものを除いた最大値」をO(1)で取れるのが主な使い道。
    同じ属性のものは最大のものだけを残すので、上位2つは必ず異なる属性になる。

    こう使う:

    - 最大値を取るが、1つだけ使えないものがある（属性に「そのもののid」を入れる）
    - 2つ選ぶが、同じグループからは選べない（属性にグループ番号を入れる）
    - 全方位木DPや木DPで、子の最大値から「その子を除いた最大値」を作る

    値は比較できれば何でもよいが、Noneは「値なし」の印に使うので入れられない。
    可換モノイドなので、``e=Top2()``・``op=Top2.op`` としてセグメント木にも載せられる
    （下の例。詳しくは USAGE_SegTree.md の「Top2 を載せる」）。

    使い方::

        top = Top2()
        top.add(5, "a")          # 値5、属性"a"
        top.add(3, "b")
        top.add(9, "a")          # 属性"a"の中では最大のものだけ残る
        top.value1, top.key1     # (9, 'a')
        top.value2, top.key2     # (3, 'b')
        top.max_excluding("a")   # 3（属性"a"を除いた最大値）
        top.max_excluding("b")   # 9

    セグメント木に載せる例（区間の中で属性kを除いた最大値）::

        from atcoder.segtree import SegTree

        seg = SegTree(Top2.op, Top2(), [Top2(v, k) for v, k in zip(values, keys)])
        seg.set(i, Top2(x, key))           # 1点更新は新しい Top2 で置き換える
        seg.prod(l, r).max_excluding(k)    # 区間[l, r)で属性k以外の最大値

    遅延セグメント木に載せる例（区間の値に同じ数を足す）::

        from atcoder.lazysegtree import LazySegTree

        def mapping(f: int, x: Top2) -> Top2:
            if f == 0 or x.value1 is None:
                return x
            if x.value2 is None:
                return Top2(x.value1 + f, x.key1)
            return Top2(x.value1 + f, x.key1, x.value2 + f, x.key2)

        seg = LazySegTree(
            Top2.op, Top2(), mapping, lambda f, g: f + g, 0,
            [Top2(v, k) for v, k in zip(values, keys)],
        )
        seg.apply(l, r, c)                 # 区間[l, r)の値に c を足す
        seg.prod(l, r).max_excluding(k)

    セグメント木から取り出したもの（ ``get`` ・ ``prod`` ・ ``all_prod`` の結果）には ``add`` しない
    （木の中のノードや単位元そのものが返ることがあり、木が壊れる）。
    さらに値を足したいときは ``seg.prod(l, r).merge(Top2(x, key))`` のように新しく作る。

    https://github.com/yasyasyu/local-lib/blob/master/top2.py
    """

    __slots__ = ("value1", "key1", "value2", "key2")

    def __init__(
        self,
        value: V | None = None,
        key: K | None = None,
        value2: V | None = None,
        key2: K | None = None,
    ) -> None:
        """値が1つだけ入った状態、または引数なしで空の状態を作る。O(1)

        ``value2`` ・ ``key2`` は ``merge`` の中で2つ目まで一度に作るためのもの。
        渡すときは ``value >= value2`` かつ ``key != key2`` を守ること。

        :param value: 最初に入れる値（省略すると空）
        :param key: その値の属性
        :param value2: 2番目の値（省略すると無し）
        :param key2: 2番目の値の属性
        """
        self.value1 = value
        self.key1 = key
        self.value2 = value2
        self.key2 = key2

    def add(self, value: V, key: K) -> None:
        """値と属性の組を1つ追加する（破壊的）。O(1)

        :param value: 追加する値
        :param key: その値の属性
        """
        if self.value1 is None:
            self.value1 = value
            self.key1 = key
        elif key == self.key1:
            if value > self.value1:
                self.value1 = value
        elif self.value2 is not None and key == self.key2:
            if value > self.value2:
                self.value2 = value
                if value > self.value1:
                    self.value1, self.value2 = self.value2, self.value1
                    self.key1, self.key2 = self.key2, self.key1
        elif value > self.value1:
            self.value2, self.key2 = self.value1, self.key1
            self.value1, self.key1 = value, key
        elif self.value2 is None or value > self.value2:
            self.value2, self.key2 = value, key

    def merge(self, other: "Top2[V, K]") -> "Top2[V, K]":
        """2つを併合した新しいTop2を返す（自分は変えない）。O(1)

        :param other: 併合する相手
        :return: 併合した結果
        :rtype: Top2[V, K]
        """
        # セグメント木に載せると何百万回も呼ばれるので、add を使わず直接書き、
        # 新しいオブジェクトを必ず1つだけ作る（引数をそのまま返すと、
        # 結果に add したときに元のノードまで変わってしまうため）
        a, b = self, other
        if b.value1 is None:
            return Top2(a.value1, a.key1, a.value2, a.key2)
        if a.value1 is None:
            return Top2(b.value1, b.key1, b.value2, b.key2)
        if a.value1 < b.value1:
            a, b = b, a
        # a.value1 が全体の最大。2番目は「属性が a.key1 でないもの」の最大で、
        # 候補は a.value2 と、b のうち属性が a.key1 でない方の大きいもの
        if b.key1 != a.key1:
            value, key = b.value1, b.key1
        else:
            value, key = b.value2, b.key2
        if value is not None and (a.value2 is None or value > a.value2):
            return Top2(a.value1, a.key1, value, key)
        return Top2(a.value1, a.key1, a.value2, a.key2)

    @staticmethod
    def op(a: "Top2[V, K]", b: "Top2[V, K]") -> "Top2[V, K]":
        """セグメント木に載せるための二項演算（``merge`` と同じ）。O(1)"""
        return a.merge(b)

    def max_excluding(self, key: K, default: Any = None) -> Any:
        """属性がkeyのものを除いた最大値を返す。O(1)

        :param key: 除く属性
        :param default: 残りが無いときに返す値
        :return: 属性がkey以外の値の最大値
        """
        if self.value1 is None:
            return default
        if self.key1 != key:
            return self.value1
        return default if self.value2 is None else self.value2

    def items(self) -> list[tuple[V, K]]:
        """保持している(値, 属性)を大きい順に返す（0〜2個）。O(1)

        :return: (値, 属性)のリスト
        :rtype: list[tuple[V, K]]
        """
        if self.value1 is None:
            return []
        if self.value2 is None:
            return [(self.value1, self.key1)]
        return [(self.value1, self.key1), (self.value2, self.key2)]

    def add_all(self, pairs: Iterable[tuple[V, K]]) -> None:
        """(値, 属性)の列をまとめて追加する（破壊的）。O(N)

        :param pairs: ``(値, 属性)`` の列
        """
        for value, key in pairs:
            self.add(value, key)

    def __repr__(self) -> str:
        return f"Top2({self.items()})"
