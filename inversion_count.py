from typing import Sequence, TypeVar

from atcoder.fenwicktree import FenwickTree

from .compress import compress

T = TypeVar("T")


def inversion_count(A: Sequence[T]) -> int:
    """転倒数（i < j かつ a[i] > a[j] となる組の個数）を返す。O(N log N)

    値は比較できて、ハッシュ化できれば何でもよい（座標圧縮は中で行う）。等しい値の組は数えない。
    左から順に見て、前にある i 個のうち「自分以下のもの」以外を FenwickTree で数える。
    バブルソートで隣を入れ替える回数の最小値と同じ。

    使い方::

        inversion_count([3, 1, 2])     # 2（(3, 1) と (3, 2)）
        inversion_count([1, 1, 1])     # 0

    https://github.com/yasyasyu/local-lib/blob/master/inversion_count.py
    """
    rank = compress(A)
    bit = FenwickTree(len(rank))
    count = 0
    for i, value in enumerate(A):
        count += i - bit.sum(0, rank[value] + 1)
        bit.add(rank[value], 1)
    return count
