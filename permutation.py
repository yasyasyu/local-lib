from collections import Counter
from math import factorial
from typing import Iterable, Iterator, Sequence, TypeVar

T = TypeVar("T")


def next_permutation(arr: list[T]) -> bool:
    """辞書順で次の順列に破壊的に並べ替える。O(N)

    C++ の ``std::next_permutation`` と同じ仕様。
    同じ値が混ざっていてもよい（多重集合の並べ替えとして次のものになる）。
    最後の順列（降順に並んでいる）だったときは昇順に戻して False を返すので、
    昇順の列から始めて while で回すと全ての並べ方を1周できる。
    全部を順に見るだけなら ``distinct_permutations`` の for 文の方が書きやすい。
    こちらは、途中の並べ方から次に進めたいとき用。

    使い方::

        arr = [1, 2, 3]
        while True:
            print(arr)  # [1, 2, 3] -> [1, 3, 2] -> ... -> [3, 2, 1]
            if not next_permutation(arr):
                break

    :param arr: 並べ替える列（破壊的に変更する）
    :return: 次の順列があったかどうか
    :rtype: bool

    https://github.com/yasyasyu/local-lib/blob/master/permutation.py
    """
    # 右から見て、初めて「次の要素より小さい」位置を探す
    i = len(arr) - 2
    while i >= 0 and arr[i] >= arr[i + 1]:
        i -= 1
    if i < 0:
        arr.reverse()
        return False
    # arr[i+1:] は降順。その中で arr[i] より大きい最小の要素と交換する
    j = len(arr) - 1
    while arr[j] <= arr[i]:
        j -= 1
    arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1 :] = reversed(arr[i + 1 :])
    return True


def prev_permutation(arr: list[T]) -> bool:
    """辞書順で前の順列に破壊的に並べ替える。O(N)

    C++ の ``std::prev_permutation`` と同じ仕様。最初の順列（昇順に並んでいる）だったときは降順に戻して False を返す。

    使い方::

        arr = [3, 2, 1]
        prev_permutation(arr)  # True, arr は [3, 1, 2]

    :param arr: 並べ替える列（破壊的に変更する）
    :return: 前の順列があったかどうか
    :rtype: bool
    """
    i = len(arr) - 2
    while i >= 0 and arr[i] <= arr[i + 1]:
        i -= 1
    if i < 0:
        arr.reverse()
        return False
    j = len(arr) - 1
    while arr[j] >= arr[i]:
        j -= 1
    arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1 :] = reversed(arr[i + 1 :])
    return True


def distinct_permutations(arr: Iterable[T], reverse: bool = False) -> Iterator[tuple[T, ...]]:
    """異なる並べ方を全て辞書順に列挙するイテレータ。1つあたり O(N)

    ``itertools.permutations`` と違い、同じ値が混ざっていても同じ並べ方は1回しか出さない。
    また、入力の並び順によらず必ず辞書順（昇順の並べ方から）で出す。
    中で ``next_permutation`` を使っている（C++ の do-while ループに当たる）。

    使い方::

        for perm in distinct_permutations([1, 0, 1]):
            print(perm)  # (0, 1, 1) -> (1, 0, 1) -> (1, 1, 0)

        list(distinct_permutations([0, 1, 2], reverse=True))  # (2, 1, 0) から逆順に

    :param arr: 並べ替える要素の集まり（順番は問わない）
    :param reverse: True なら辞書順の逆（降順の並べ方から ``prev_permutation`` で）
    :return: 並べ方をタプルで返すイテレータ
    :rtype: Iterator[tuple[T, ...]]
    """
    current = sorted(arr, reverse=reverse)
    step = prev_permutation if reverse else next_permutation
    while True:
        yield tuple(current)
        if not step(current):
            return


def permutation_rank(arr: Sequence[T]) -> int:
    """列が、同じ要素を並べ替えた列全体の中で辞書順の何番目かを返す（0-indexed）。O(N^2)

    同じ値が混ざっていてもよい（同じ列どうしは1つと数える）。
    ``permutation_at`` と逆の変換で、順列と整数を相互に変換できる。

    使い方::

        permutation_rank([2, 0, 1])     # 4（[0,1,2] [0,2,1] [1,0,2] [1,2,0] [2,0,1] の5番目）
        permutation_rank([1, 1, 0])     # 2（[0,1,1] [1,0,1] [1,1,0]）

    :param arr: 順位を求める列
    :return: 辞書順の順位（0-indexed）
    :rtype: int
    """
    count = Counter(arr)
    values = sorted(count)
    rest = len(arr)
    # ways: 残っている要素の並べ方の総数
    ways = factorial(rest)
    for c in count.values():
        ways //= factorial(c)

    rank = 0
    for x in arr:
        for v in values:
            if v >= x:
                break
            # v を先頭に置いたときの残りの並べ方の総数
            rank += ways * count[v] // rest
        ways = ways * count[x] // rest
        count[x] -= 1
        rest -= 1
    return rank


def permutation_at(arr: Sequence[T], rank: int) -> list[T]:
    """同じ要素を並べ替えた列のうち、辞書順でrank番目（0-indexed）のものを返す。O(N^2)

    同じ値が混ざっていてもよい。``arr`` は要素の集まり（多重集合）としてだけ使うので、
    並び順は何でもよい。``permutation_rank`` と逆の変換。

    使い方::

        permutation_at([0, 1, 2], 4)  # [2, 0, 1]
        permutation_at([0, 1, 1], 2)  # [1, 1, 0]

    :param arr: 並べ替える要素の集まり（順番は問わない）
    :param rank: 辞書順の順位（0-indexed）
    :return: rank番目の並べ方
    :rtype: list[T]
    :raises IndexError: rankが並べ方の総数以上、または負のとき
    """
    count = Counter(arr)
    values = sorted(count)
    rest = len(arr)
    ways = factorial(rest)
    for c in count.values():
        ways //= factorial(c)
    if not 0 <= rank < ways:
        raise IndexError(f"rankは0以上{ways}未満である必要がある: {rank}")

    result: list[T] = []
    for _ in range(rest):
        for v in values:
            if count[v] == 0:
                continue
            # v を先頭に置いたときの残りの並べ方の総数
            w = ways * count[v] // rest
            if rank < w:
                result.append(v)
                ways = w
                count[v] -= 1
                rest -= 1
                break
            rank -= w
    return result
