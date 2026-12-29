import heapq
from typing import Iterable


def mex(values: Iterable[int]) -> int:
    """含まれない最小の非負整数（mex）を返す。O(N)

    使い方::

        mex([0, 1, 3])  # 2
        mex([1, 2])     # 0

    :param values: 整数の列（負の数が混ざっていてもよい）
    :return: mex
    :rtype: int

    https://github.com/yasyasyu/local-lib/blob/master/mex.py
    """
    present = set(values)
    result = 0
    while result in present:
        result += 1
    return result


class DynamicMex:
    """値の追加・削除をしながら、mex（含まれない最小の非負整数）を取る多重集合。

    値ごとの個数と、「個数が0になったことのある値」のヒープを持ち、
    mexを聞かれたら、ヒープの先頭から個数が0でないものを捨てる（遅延削除）。

    mexは要素数を超えないので、 ``max_value`` には「ありうる要素数の最大」を渡せばよい
    （長さNの列を書き換えるならN）。 ``max_value`` より大きい値と負の値は、mexに関係しないので数えない。

    使い方::

        dynamic_mex = DynamicMex(5, [0, 1, 3])
        dynamic_mex.mex()        # 2
        dynamic_mex.add(2)
        dynamic_mex.mex()        # 4
        dynamic_mex.discard(0)
        dynamic_mex.mex()        # 0

        # 長さNの列Aの1点書き換え（ABC330 E）
        dynamic_mex = DynamicMex(N, A)
        dynamic_mex.discard(A[i])
        A[i] = x
        dynamic_mex.add(x)
        print(dynamic_mex.mex())

    https://github.com/yasyasyu/local-lib/blob/master/mex.py
    """

    def __init__(self, max_value: int, values: Iterable[int] = ()) -> None:
        """mexの候補を0以上max_value+1以下として作る。O(max_value + len(values))

        :param max_value: 数える値の最大（ありうる要素数の最大を渡せばよい）
        :param values: 最初に入れる値の列
        """
        self.max_value = max_value
        # counts[v]: 値vの個数（v = max_value + 1 は番人で、常に0）
        self.counts = [0] * (max_value + 2)
        for x in values:
            if 0 <= x <= max_value:
                self.counts[x] += 1
        # 個数が0の値の候補（昇順のリストはそのままヒープになっている）
        self.missing = [v for v in range(max_value + 2) if self.counts[v] == 0]

    def add(self, x: int) -> None:
        """xを1個追加する。O(1)

        :param x: 追加する値
        """
        if 0 <= x <= self.max_value:
            self.counts[x] += 1

    def discard(self, x: int) -> bool:
        """xを1個削除する。O(log max_value)

        ``max_value`` より大きい値・負の値は数えていないので、常に True を返す。

        :param x: 削除する値
        :return: 削除できたかどうか（数えている範囲にxが無ければ False）
        :rtype: bool
        """
        if not 0 <= x <= self.max_value:
            return True
        if self.counts[x] == 0:
            return False
        self.counts[x] -= 1
        if self.counts[x] == 0:
            heapq.heappush(self.missing, x)
        return True

    def mex(self) -> int:
        """mexを返す。ならしO(log max_value)

        :return: 含まれない最小の非負整数
        :rtype: int
        """
        while self.counts[self.missing[0]] > 0:
            heapq.heappop(self.missing)
        return self.missing[0]

    def count(self, x: int) -> int:
        """xの個数を返す（数えていない値は0）。O(1)

        :param x: 数える値
        :return: xの個数
        :rtype: int
        """
        if 0 <= x <= self.max_value:
            return self.counts[x]
        return 0
