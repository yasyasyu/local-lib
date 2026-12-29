# Local Library

競技プログラミング用のローカルライブラリとツール群です。

## ライブラリ一覧

ファイルはフォルダを分けず全て直下に置いている（提出用に`expander`で展開する際のimportを短く保つため）。
その代わり、ここでカテゴリ別に索引を作っておく。

### Union-Find系

| ファイル | 内容 |
| --- | --- |
| `union_find.py` | 改造用のUnion-Findのベース（普通に使うなら`atcoder.dsu`。改造の方針と改造ポイントをコメントで示している） |
| `potential_union_find.py` | 重み付きUnion-Find（重みは任意の群。既定は整数の足し算。XOR・mod 2・非可換な群も可） |
| `monoid_union_find.py` | 集合ごとにモノイドの値を載せたUnion-Find（要素数・和・最小値・辺の本数などを`op`と`v`で指定） |
| `rollback_union_find.py` | rollback（undo）可能なUnion-Find |

### データ構造（集合・ヒープなど）

| ファイル | 内容 |
| --- | --- |
| `sorted_set.py` | 昇順ソート済み集合（重複なし） |
| `sorted_multi_set.py` | 昇順ソート済み多重集合（重複あり） |
| `interval_set.py` | 区間の集合を管理するデータ構造（`sorted_multi_set.py`に依存） |
| `bucket_list.py` | 平方分割による可変長リスト |
| `deletable_heap.py` | 削除可能なヒープ |
| `persistent_stack.py` | 永続スタック |
| `li_chao_tree.py` | Li Chao Tree（直線群の最小値クエリ） |
| `trie.py` | 文字列Trie木、およびXORクエリ用のBinaryTrie |
| `fenwick_tree_2d.py` | 2次元Fenwick Tree（点更新・矩形和取得。列方向に`ac-library-python`の`FenwickTree`を使う）。座標が疎なとき用の`SparseFenwickTree2D`（更新する点を先に渡し、必要なところだけ作る）も同じファイルにある |
| `segment_tree_2d.py` | 2次元セグメント木（点更新・矩形集約、任意の可換モノイド用。列方向に`ac-library-python`の`SegTree`を使う） |
| `rollback_segtree.py` | rollback（undo）可能なセグメント木（「各 i について一部の点だけ変えて集約し、元に戻す」用。`ac-library-python`の`SegTree`を使う） |
| `dual_segtree.py` | 双対セグメント木（区間作用・1点取得。`LazySegTree`から区間集約を除いたもの。`ac-library-python`には無いため実装） |
| `sparse_table.py` | Sparse Table（変更のない配列の区間min/max/gcdなどをO(1)で取得。冪等な演算のみ） |
| `wavelet_matrix.py` | ウェーブレット行列（変更のない整数列の区間k番目・値の範囲の個数・前後の値をO(log σ)で取得） |
| `top2.py` | 値と属性の組の上位2つを保持する（「ある属性を除いた最大値」をO(1)で取得。可換モノイドなのでセグメント木にも載る） |
| `top_k_sum.py` | 値の追加・削除をしながら、大きい方（小さい方）からK個の和を保つ（Kも途中で変えられる。1点書き換え・スライド窓用。`deletable_heap.py`に依存） |
| `mex.py` | mex、および値の追加・削除をしながらmexを取る`DynamicMex` |
| `slope_trick.py` | Slope Trick（区分線形な凸関数のDP。\|x−a\|を足す・累積min・平行移動・区間でのminを取る遷移など） |

セグメント木・遅延セグメント木・Fenwick Tree（1次元）など`ac-library-python`にある機能は実装せず、
[USAGE_SegTree.md](USAGE_SegTree.md)に使い方一覧をまとめている。`fenwick_tree_2d.py`・
`segment_tree_2d.py`・`rollback_segtree.py`は、中身に`ac-library-python`の`FenwickTree`/`SegTree`を
そのまま利用しているため、この3ファイルだけ`ac-library-python`が必要
（他のファイルは標準ライブラリのみで動作する）。

### グラフ・木

| ファイル | 内容 |
| --- | --- |
| `strongly_connected_components.py` | 強連結成分分解（Kosaraju法） |
| `topological_sort.py` | トポロジカルソート |
| `kruskal.py` | クラスカル法による最小全域木（`union_find.py`に依存） |
| `dijkstra.py` | 単一始点最短路（ダイクストラ法） |
| `bellman_ford.py` | 単一始点最短路（ベルマンフォード法、負閉路検出対応） |
| `warshall_floyd.py` | 全点対最短路（ワーシャルフロイド法） |
| `euler_tour.py` | オイラーツアー（深さ・部分木の管理） |
| `doubling.py` | ダブリング（写像の高速反復適用） |
| `functional_graph.py` | Functional Graph（出次数1のグラフ）をサイクルと木に分解する（サイクルまでの距離・入るサイクル・到達できる頂点数、K回移動した先をメモリO(N)・O(log N)で） |
| `lca.py` | 最小共通祖先（LCA、`doubling.py`に依存） |
| `tree_order.py` | 再帰を使わない木の走査（BFS順と親。木DPの土台） |
| `tree_dp.py` | 木DP（根を1つ決めて部分木の値を求める。引数は`rerooting_tree_dp.py`と同じ。`tree_order.py`に依存） |
| `rerooting_tree_dp.py` | 全方位木DP（`op`・`e`・`add_vertex`・`add_edge`を渡す。`tree_order.py`に依存） |
| `hld.py` | HL分解（パス・部分木を列の区間にする。LCA・距離・k個上の祖先も。`tree_order.py`に依存） |
| `lowlink.py` | lowlinkによる橋・関節点の列挙（再帰なし、多重辺対応） |
| `zero_one_bfs.py` | 0-1 BFS（辺の重みが0か1のグラフの単一始点最短路） |

### 数学

| ファイル | 内容 |
| --- | --- |
| `_math.py` | 約数列挙・素数篩・素因数分解・相異なる素因数の列挙・区間篩 |
| `pollard_rho.py` | 高速な素数判定（Miller-Rabin）・素因数分解（Pollardのρ法）。10^18程度まで |
| `smallest_prime_factor.py` | 最小素因数の篩（N以下の数の素因数分解・約数列挙をO(log x)で。たくさんの数を分解するとき用） |
| `isqrt.py` | 整数の平方根（floor） |
| `combinatorics.py` | mod付き組合せ論（階乗・逆元テーブルによるnCr等） |
| `matrix_pow.py` | 行列累乗（繰り返し二乗法） |

### 文字列

| ファイル | 内容 |
| --- | --- |
| `rolling_hash.py` | ローリングハッシュ |
| `lcs.py` | 最長共通部分列（LCS） |
| `manacher.py` | Manacher法（各中心の最長回文。偶数長も対応） |
| `kmp.py` | KMP法（失敗関数・パターン検索・最小周期） |
| `aho_corasick.py` | Aho-Corasick法（複数パターンの同時検索・出現回数。状態遷移はDPにも使える） |

### 幾何

| ファイル | 内容 |
| --- | --- |
| `geometry.py` | 凸包・線分交差判定・点と多角形の内外判定 |
| `arg_sort.py` | 偏角ソート（整数の外積のみで誤差なし。始線の向き・始線ちょうどの点を先頭/末尾にするかを指定可。比較関数`arg_cmp`も提供。`cmp_sort.py`に依存） |

### クエリ処理テクニック

| ファイル | 内容 |
| --- | --- |
| `mo.py` | Moのアルゴリズム（オフライン区間クエリの高速化） |

### 配列・グリッド操作

| ファイル | 内容 |
| --- | --- |
| `cumulative_sum_2d.py` | 2次元累積和 |
| `compress.py` | 座標圧縮 |
| `lis.py` | 最長増加部分列（各要素で終わる長さ・復元。狭義/広義を選べる） |
| `inversion_count.py` | 転倒数（`FenwickTree`で数える。座標圧縮は中で行う） |
| `cmp_sort.py` | 比較関数を渡せる安定ソート（PyPyでは`cmp_to_key`より数倍速いマージソート） |
| `comparators.py` | 比較関数の部品集（分数の比較`frac_cmp`、連結の比較`concat_cmp`、交換論法`exchange_cmp`、組み合わせ用の`key_cmp`/`reverse_cmp`/`then_cmp`、順序の検査`check_cmp`） |
| `array_binary_search.py` | 配列上の二分探索（比較関数を渡せる`lower_bound`/`upper_bound`、述語で区切る`partition_point`） |
| `permutation.py` | 次／前の順列への並べ替え（C++と同じ仕様の`next_permutation`/`prev_permutation`。重複あり可）、異なる並べ方を辞書順に列挙するイテレータ`distinct_permutations`、列と辞書順の順位の相互変換（`permutation_rank`/`permutation_at`） |
| `rle.py` | ランレングス圧縮 |
| `rotate90.py` | グリッドの90度回転・転置 |
| `grid_trim.py` | グリッドの余白トリム |
| `bit_partial_set.py` | ビットマスクの部分集合列挙 |

### テンプレート／開発ツール

| ファイル | 内容 |
| --- | --- |
| `decision_binary_search.py` | 答えで二分探索する（めぐる式。判定関数`is_ok`を引数で渡す。配列上の二分探索は`array_binary_search.py`） |
| `experiment.py` | 考察のための実験用の道具（小さい入力の全列挙・操作の全探索・表示・全探索との比較。ローカル専用） |
| `experiment_template.py` | 実験用テンプレート（`d:\work`で`.\exp.ps1`を実行すると`exp.py`として作られる。`brute`/`solve`を書き換えて使う） |
| `review.py` | 考察の振り返りノート（`REVIEW_NOTES.md`）に記録するスクリプト（`d:\work`で`.\review.ps1`から使う。解き直す日の管理・型ごとの集計） |
| `add_treeview.py` | セグ木風クラスに`__str__`でツリー表示を追加するデコレータ |
| `_parser.py` | 四則演算パーサー |

考察が必要な問題（ARC の A・B など）の進め方と、実験用の道具の使い方は
[THINKING_GUIDE.md](THINKING_GUIDE.md) にまとめている。

各モジュールに対応するテストは `tests/test_*.py` にあります。以下でまとめて実行できます。

```bash
python -m unittest discover -s tests -p "test_*.py"
```

---

## expander（提出用インポート展開ツール）

Pythonファイル内のローカルライブラリのインポート文を展開して、1つのファイルにまとめるツールです。競技プログラミングの提出時に便利です。

**別リポジトリ [yasyasyu/py-import-expander](https://github.com/yasyasyu/py-import-expander) として切り出し、このリポジトリには`expander`ディレクトリにgit submoduleとして組み込んでいます。** 使い方・プルーニング（使っている名前だけを展開する機能）・クラス構造・制限事項などの詳細はそちらのREADMEを参照してください。

### セットアップ

このリポジトリをcloneした直後はsubmoduleの中身が空なので、以下のどちらかで取得する。

```bash
# clone時にsubmoduleも一緒に取得する場合
git clone --recurse-submodules https://github.com/yasyasyu/local-lib.git

# すでにcloneしてある場合
git submodule update --init
```

### 使い方

```bash
python expander/expander.py main.py local_lib > output.py
```

### submoduleの更新

`py-import-expander`側で更新があった場合、このリポジトリ側のsubmoduleを最新に追従させるには:

```bash
git submodule update --remote expander
git add expander
git commit -m "expanderを最新化"
```
