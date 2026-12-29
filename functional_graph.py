from bisect import bisect_right


class FunctionalGraph:
    """Functional Graph（各頂点から出る辺がちょうど1本の有向グラフ）を、サイクルと木に分解する。

    どの頂点からたどっても、いつかちょうど1つのサイクルに入る。各頂点について
    「サイクルまでの距離」「最初に入るサイクルの頂点」「そのサイクル」を求めておき、
    K回移動した先をO(log N)で答える。ダブリングと違い、Kが10^18でもメモリはO(N)。
    再帰は使わない。

    使い方::

        to = [1, 2, 0, 0, 3, 5]   # 頂点iから to[i] へ辺がある（0-indexed）
        graph = FunctionalGraph(to)
        graph.cycles              # [[0, 1, 2], [5]]（辿る順）
        graph.distance_to_cycle   # [0, 0, 0, 1, 2, 0]
        graph.entry               # [0, 1, 2, 0, 0, 5]（最初に入るサイクルの頂点）
        graph.kth(4, 10**18)      # 頂点4から10^18回移動した先
        graph.reachable_count(4)  # 5（4, 3, 0, 1, 2 に到達できる。ABC357 E）

    属性（全て頂点番号で引くリスト）:

    - ``cycles``: サイクルの一覧。 ``cycles[c][i + 1] == to[cycles[c][i]]``
    - ``cycle_id[v]``: vが最後に入るサイクルの番号（ ``cycles`` の添字）
    - ``on_cycle[v]``: vがサイクル上にあるか
    - ``distance_to_cycle[v]``: vからサイクルに入るまでの移動回数（サイクル上なら0）
    - ``entry[v]``: vから進んで最初に着くサイクル上の頂点（サイクル上ならv自身）
    - ``cycle_position[v]``: サイクル上の頂点vが ``cycles[cycle_id[v]]`` の何番目か（木の頂点は-1）

    https://github.com/yasyasyu/local-lib/blob/master/functional_graph.py
    """

    def __init__(self, to: list[int]) -> None:
        """分解する。O(N)

        :param to: 各頂点の移動先（0-indexed）
        """
        n = len(to)
        self.to = to
        self.cycles: list[list[int]] = []
        self.cycle_id = [-1] * n
        self.on_cycle = [False] * n
        self.cycle_position = [-1] * n

        # 1. サイクルを見つける。0: 未訪問、1: いま辿っている途中、2: 済み
        state = [0] * n
        for start in range(n):
            if state[start] != 0:
                continue
            path = []
            v = start
            while state[v] == 0:
                state[v] = 1
                path.append(v)
                v = to[v]
            if state[v] == 1:
                # path の中の v 以降がサイクル
                cycle = path[path.index(v) :]
                c = len(self.cycles)
                for i, u in enumerate(cycle):
                    self.cycle_id[u] = c
                    self.on_cycle[u] = True
                    self.cycle_position[u] = i
                self.cycles.append(cycle)
            for u in path:
                state[u] = 2

        # 2. サイクル上の頂点を根として、逆向きの辺で木をたどる（行きがけ順）
        children: list[list[int]] = [[] for _ in range(n)]
        for v in range(n):
            if not self.on_cycle[v]:
                children[to[v]].append(v)
        self.distance_to_cycle = [0] * n
        self.entry = list(range(n))
        # 行きがけ順の番号と、深さごとの「行きがけ順の番号の一覧」（昇順）
        self._preorder = [0] * n
        self._preorders_at_depth: list[list[int]] = [[]]
        self._vertices_at_depth: list[list[int]] = [[]]
        order = 0
        for root in range(n):
            if not self.on_cycle[root]:
                continue
            stack = [root]
            while stack:
                v = stack.pop()
                depth = self.distance_to_cycle[v]
                self._preorder[v] = order
                order += 1
                if depth == len(self._preorders_at_depth):
                    self._preorders_at_depth.append([])
                    self._vertices_at_depth.append([])
                self._preorders_at_depth[depth].append(self._preorder[v])
                self._vertices_at_depth[depth].append(v)
                for child in children[v]:
                    self.distance_to_cycle[child] = depth + 1
                    self.entry[child] = self.entry[v]
                    self.cycle_id[child] = self.cycle_id[v]
                    stack.append(child)

    def kth(self, v: int, k: int) -> int:
        """頂点vからk回移動した先の頂点を返す。O(log N)

        :param v: 出発する頂点
        :param k: 移動回数（0以上）
        :return: 着いた頂点
        :rtype: int
        """
        depth = self.distance_to_cycle[v]
        if k <= depth:
            # 木の上でk個上の祖先。深さ depth - k の頂点のうち、
            # 行きがけ順の番号がv以下で最大のものが祖先になる
            target = depth - k
            i = bisect_right(self._preorders_at_depth[target], self._preorder[v]) - 1
            return self._vertices_at_depth[target][i]
        entry = self.entry[v]
        cycle = self.cycles[self.cycle_id[v]]
        return cycle[(self.cycle_position[entry] + k - depth) % len(cycle)]

    def cycle_length(self, v: int) -> int:
        """頂点vが最後に入るサイクルの長さを返す。O(1)

        :param v: 頂点
        :return: サイクルの長さ
        :rtype: int
        """
        return len(self.cycles[self.cycle_id[v]])

    def reachable_count(self, v: int) -> int:
        """頂点vから（0回以上の移動で）到達できる頂点の個数を返す。O(1)

        :param v: 頂点
        :return: 到達できる頂点の個数（v自身を含む）
        :rtype: int
        """
        return self.distance_to_cycle[v] + self.cycle_length(v)
