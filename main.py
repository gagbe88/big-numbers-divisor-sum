import os
from math import gcd, isqrt

TOP = 100000

_sieve = bytearray(b'\x01' * (TOP + 1))
_sieve[0] = _sieve[1] = 0
for _i in range(2, isqrt(TOP) + 1):
    if _sieve[_i]:
        _start = _i * _i
        _sieve[_start::_i] = bytes((TOP - _start) // _i + 1)
SMALL = [i for i in range(2, TOP + 1) if _sieve[i]]
FAST = [p for p in SMALL if p < 1000]
REST = [p for p in SMALL if p >= 1000]

WITNESSES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
BATCH = 512


def prime(n):
    if n < 2:
        return False
    for p in WITNESSES:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in WITNESSES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n, c):
    y = 2
    r = 1
    q = 1
    g = 1
    ys = 2
    x = 2
    while g == 1:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            step = BATCH if r - k > BATCH else r - k
            for _ in range(step):
                y = (y * y + c) % n
                q = q * (x - y) % n
            g = gcd(q, n)
            k += BATCH
        r += r
    if g == n:
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
    return 0 if g == n else g


def peel(m, acc):
    stack = [m]
    while stack:
        v = stack.pop()
        if prime(v):
            acc[v] = acc.get(v, 0) + 1
            continue
        root = isqrt(v)
        if root * root == v:
            stack.append(root)
            stack.append(root)
            continue
        c = 1
        d = rho(v, c)
        while d == 0:
            c += 1
            d = rho(v, c)
        stack.append(d)
        stack.append(v // d)


def strip(m, acc, primes):
    for p in primes:
        if p * p > m:
            return m
        if m % p == 0:
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            acc[p] = e
            if m == 1:
                return 1
    return m


def sigma(n):
    acc = {}
    m = strip(n, acc, FAST)
    # A composite cofactor below 10**10 has a prime factor below 100000, so the
    # rest of the table settles it outright; above that the split search is cheaper.
    if m > 1 and m < 10 ** 10:
        m = strip(m, acc, REST)
    if m > 1:
        peel(m, acc)
    total = 1
    for p, e in acc.items():
        total *= (p ** (e + 1) - 1) // (p - 1)
    return total


def main():
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb') as f:
        tokens = f.read().split()
    known = {}
    lines = []
    for tok in tokens[1:]:
        x = int(tok)
        if x < 2:
            continue
        val = known.get(x)
        if val is None:
            val = sigma(x)
            known[x] = val
        lines.append(str(val))
    target = '/output/' + (name[:-3] if name.endswith('.in') else name) + '.out'
    with open(target, 'w') as f:
        f.write('\n'.join(lines) + '\n')


main()
