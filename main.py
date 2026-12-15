# Fast pure-Python factorer: primorial batch-GCD gate + tiered deterministic
# Miller-Rabin + unrolled Pollard-Brent. Stdlib only, deterministic.
import os
from math import gcd, isqrt

# Sieve primes < 1000 once; their product is the batch-GCD gate.
_bs = bytearray(b"\x01") * 1000
_bs[0:2] = b"\x00\x00"
for _i in range(2, 32):
    if _bs[_i]:
        _bs[_i * _i:: _i] = b"\x00" * (((999 - _i * _i) // _i) + 1)
PRIMES = [i for i in range(3, 1000) if _bs[i]]  # odd primes < 1000
del _bs, _i
GATE = 1
for _p in PRIMES:
    GATE *= _p
del _p

BASES7 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    # n odd, coprime to all primes < 1000, n >= 1000**2 assumed by caller
    # for the small tiers; deterministic for n < 2**64.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 9080191:
        bases = (31, 73)
    elif n < 4759123141:
        bases = (2, 7, 61)
    elif n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = BASES7
    nm1 = n - 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == nm1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == nm1:
                break
        else:
            return False
    return True


def rho(n):
    # Pollard-Brent, batch gcd every 128 steps, inner loops unrolled x4,
    # q reduced mod n every 4 steps, block size doubling from 8
    # (benchmarked against x1.5 growth and other starts). Deterministic
    # seed; restart with a new polynomial constant if a batch collapses
    # to g == n irrecoverably.
    c = 1
    while True:
        y = 2
        r = 8
        g = 1
        while g == 1:
            x = y
            # advance phase, unrolled
            for _ in range(r >> 2):
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
            for _ in range(r & 3):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                q = 1
                steps = r - k
                if steps > 128:
                    steps = 128
                full = steps >> 2
                for _ in range(full):
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                for _ in range(steps - (full << 2)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g != n:
            return g
        # backtrack single-step through the last batch
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1  # unlucky polynomial; deterministic restart


def factor_into(n, out):
    # Append prime factors of n (unsorted) to out. n >= 2.
    # Strip powers of two.
    t = (n & -n).bit_length() - 1
    if t:
        out.extend([2] * t)
        n >>= t
        if n == 1:
            return
    # Batch-GCD gate: one gcd finds every prime factor below 1000.
    g = gcd(n, GATE)
    if g > 1:
        for p in PRIMES:
            if p * p > g:
                break
            if g % p == 0:
                while n % p == 0:
                    out.append(p)
                    n //= p
                while g % p == 0:
                    g //= p
                if g == 1:
                    break
        if g > 1:
            # g is prime: it divides the squarefree gate and has no
            # factor <= sqrt(g) among the primes < 1000.
            while n % g == 0:
                out.append(g)
                n //= g
        if n == 1:
            return
    # n is coprime to all primes < 1000.
    if n < 1000000:
        out.append(n)  # must be prime
        return
    stack = [n]
    while stack:
        n = stack.pop()
        if is_prime(n):
            out.append(n)
            continue
        r = isqrt(n)
        if r * r == n:
            stack.append(r)
            stack.append(r)
            continue
        d = rho(n)
        stack.append(d)
        stack.append(n // d)


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(inp)[0]
    with open(os.path.join(inp, name), "rb") as f:
        data = f.read().split()
    cache = {}
    lines = []
    get = cache.get
    factor = factor_into
    for n in map(int, data[1:1 + int(data[0])]):
        line = get(n)
        if line is None:
            out = []
            factor(n, out)
            out.sort()
            line = " ".join(map(str, out))
            cache[n] = line
        lines.append(line)
    with open(os.path.join(outd, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(lines) + "\n")


main()
