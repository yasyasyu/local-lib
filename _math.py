import math


def divisors(n: int) -> list[int]:
    """nの約数を昇順に列挙する。O(sqrt(n))
    divisors(12)                  # [1, 2, 3, 4, 6, 12]

    https://github.com/yasyasyu/local-lib/blob/master/_math.py
    """
    lower, upper = [], []
    i = 1
    while i * i <= n:
        if n % i == 0:
            lower.append(i)
            if i != n // i:
                upper.append(n // i)
        i += 1
    return lower + upper[::-1]


def Eratosthenes(N: int) -> list[int]:
    """N以下の素数を昇順に列挙する（エラトステネスの篩）。O(N log log N)
    Eratosthenes(30)               # [2, 3, 5, 7, ..., 29]（30以下の素数）

    https://github.com/yasyasyu/local-lib/blob/master/_math.py
    """
    if N < 2:
        return []
    is_prime = bytearray([1]) * (N + 1)
    is_prime[0] = is_prime[1] = 0
    for p in range(2, math.isqrt(N) + 1):
        if is_prime[p]:
            # p*p未満のpの倍数は、より小さい素数ですでにふるわれている
            is_prime[p * p :: p] = bytes(len(range(p * p, N + 1, p)))
    return [i for i in range(N + 1) if is_prime[i]]


def prime_factorize(N: int) -> dict[int, int]:
    """Nを素因数分解し、{素数: 指数} の dict を素数の昇順で返す。O(sqrt(N))

    戻り値は普通の dict なので、含まれない素数を引くと KeyError になる。
    指数 0 として扱いたいときは ``exponent_of.get(p, 0)`` と書く。

    使い方::

        prime_factorize(360)     # {2: 3, 3: 2, 5: 1}

    https://github.com/yasyasyu/local-lib/blob/master/_math.py
    """
    exponent_of: dict[int, int] = {}
    exponent = 0
    while N % 2 == 0:
        exponent += 1
        N //= 2
    if exponent:
        exponent_of[2] = exponent
    # 2 で割り切ったので、奇数だけ試せばよい
    factor = 3
    while factor * factor <= N:
        if N % factor == 0:
            exponent = 0
            while N % factor == 0:
                exponent += 1
                N //= factor
            exponent_of[factor] = exponent
        factor += 2
    if N != 1:
        exponent_of[N] = 1

    return exponent_of


def distinct_prime_factors(N: int) -> list[int]:
    """Nの素因数を、重複なしで昇順に列挙する。O(sqrt(N))

    指数がいらないときは prime_factorize より軽い。

    使い方::

        distinct_prime_factors(360)    # [2, 3, 5]

    https://github.com/yasyasyu/local-lib/blob/master/_math.py
    """
    primes: list[int] = []
    if N % 2 == 0:
        primes.append(2)
        while N % 2 == 0:
            N //= 2
    # 2 で割り切ったので、奇数だけ試せばよい
    factor = 3
    while factor * factor <= N:
        if N % factor == 0:
            primes.append(factor)
            while N % factor == 0:
                N //= factor
        factor += 2
    if N > 1:
        primes.append(N)
    return primes


def section_prime_sieve(L: int, R: int) -> list[bool]:
    """区間 [L, R] の各整数が素数かどうかを判定する（区間篩）。O(sqrt(R) log log R + (R - L) log log R)
    section_prime_sieve(14, 30)    # [L,R]の各値が素数かどうかのbool列

    戻り値は長さ R-L+1 のbool列で、値vの判定結果は is_prime_section[v-L] に入る。

    https://github.com/yasyasyu/local-lib/blob/master/_math.py
    """
    # √R 以下の素数を炙り出すための篩
    sqrt_R = int(math.sqrt(R) + 0.1)
    is_prime = [True] * (sqrt_R + 1)

    # L 以上 R 以下の整数vが素数かどうか
    # その答えは is_prime_section[v-L] に格納される
    is_prime_section = [True] * (R - L + 1)

    # 篩
    for p in range(2, sqrt_R + 1):
        # すでに合成数であるものはスキップする
        if not is_prime[p]:
            continue

        # p 以外の p の倍数から素数ラベルを剥奪
        q = p * 2
        while q * q <= R:
            is_prime[q] = False
            q += p

        # L 以上の最小の p の倍数
        start = -(-L // p) * p
        if start == p:
            start = p * 2

        # L 以上 R 以下の整数のうち、p の倍数をふるう
        q = start
        while q <= R:
            is_prime_section[q - L] = False
            q += p

    # 1 は素数ではないが、上記のふるいでは素数の倍数としては除外されない
    if L <= 1 <= R:
        is_prime_section[1 - L] = False

    return is_prime_section
