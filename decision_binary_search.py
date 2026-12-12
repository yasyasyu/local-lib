from typing import Callable


def binary_search(ng: int, ok: int, is_ok: Callable[[int], bool]) -> int:
    """めぐる式二分探索。is_ok が True になる側の境界の値を返す。

    :param ng: is_ok が False になる値。
    :param ok: is_ok が True になる値（ng との大小は逆でもよい）。
    :param is_ok: 判定関数。ng と ok の間で True / False が1回だけ切り替わること。
    :return: is_ok が True になる値のうち、最も ng に近いもの。

    最小値・最大値を求める問題を、「x で条件を満たせるか」という決定問題（is_ok）に言い換えて解く。

    ng と ok 自身に対しては is_ok を呼ばない（範囲外の値を番兵として渡せる）。

    計算量: O(log abs(ok - ng)) 回 is_ok を呼ぶ（is_ok 1回がO(f)なら全体でO(f log abs(ok - ng))）。

    使い方::

        # 条件を満たす最小値（ng < ok）
        binary_search(-1, 10, lambda x: x * x >= 10)  # 4

        # 条件を満たす最大値（ok < ng）
        binary_search(10, 0, lambda x: x * x <= 10)  # 3

    https://github.com/yasyasyu/local-lib/blob/master/decision_binary_search.py
    """
    while abs(ok - ng) > 1:
        mid = (ok + ng) // 2
        if is_ok(mid):
            ok = mid
        else:
            ng = mid
    return ok
