#!/usr/bin/env python3
"""Divisor Sum Sprint: exact sigma(X) for X < 2^62, fast.

Strategy, cheapest test first:
  1. Strip small prime factors (primes up to 1000) -- kills smooth inputs.
  2. Perfect-square check via isqrt -- makes p**2 instant.
  3. Deterministic Miller-Rabin for < 2**64 (7 known bases) -- primes
     never reach the factoring loop.
  4. Pollard-Brent rho with batched gcd for what is left (hard semiprimes
     with ~2**31 factors need only ~sqrt(p) ~ 5e4 cheap steps).
Sigma is then the exact product over prime powers. Duplicate inputs are
memoised. Standard library only; imports are kept to sys/os/math so
interpreter startup stays lean. Input: MAKEFUN_INPUT_DIR/*.in or stdin.
"""

import os
import sys
from math import gcd, isqrt

# Primes up to 1000, generated once at import by a tiny sieve.
# Stripping these first removes most small factors for almost free.
def _small_primes(limit=1000):
    """All primes <= limit via a bytearray sieve (fast at import)."""
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * ((limit - i * i) // i + 1)
    return [i for i in range(limit + 1) if sieve[i]]


_SMALL = _small_primes()

# Deterministic Miller-Rabin bases for n < 2**64.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _is_prime(n):
    """Deterministic primality for n < 2**64 (n odd, no small factors)."""
    d = n - 1
    s = (d & -d).bit_length() - 1  # exponent of 2 in n-1
    d >>= s
    for a in _MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_brent(n):
    """Return a nontrivial factor of composite n (no small factors)."""
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                block = r - k
                if block > 256:
                    block = 256
                for _ in range(block):
                    y = (y * y + c) % n
                    q = (q * (x - y)) % n
                g = gcd(q, n)
                k += block
            r <<= 1
        if g == n:
            # Batch overshot: replay the last block one step at a time.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1  # degenerate polynomial for this n; try the next one


def _factor_into(n, counts):
    """Add the prime factorisation of n > 1 into dict counts."""
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        root = isqrt(m)
        if root * root == m:
            # Factor the root once, then double its exponents.
            sub = {}
            _factor_into(root, sub)
            for p, e in sub.items():
                counts[p] = counts.get(p, 0) + 2 * e
            continue
        if _is_prime(m):
            counts[m] = counts.get(m, 0) + 1
            continue
        d = _pollard_brent(m)
        stack.append(d)
        stack.append(m // d)


def sigma(x):
    """Sum of all positive divisors of x (2 <= x < 2**62)."""
    n = x
    counts = {}
    for p in _SMALL:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            counts[p] = e
            if n == 1:
                break
    if n > 1:
        if n == x and _is_prime(n):
            # Fast path: x itself is prime, sigma = x + 1.
            return x + 1
        _factor_into(n, counts)
    result = 1
    for p, e in counts.items():
        result *= (pow(p, e + 1) - 1) // (p - 1)
    return result


def solve(data):
    """Parse 'N then N integers' bytes, return output text."""
    nums = data.split()
    if not nums:
        return ""
    count = int(nums[0])
    values = nums[1 : 1 + count]
    cache = {}
    out = []
    append = out.append
    for token in values:
        x = int(token)
        s = cache.get(x)
        if s is None:
            s = sigma(x)
            cache[x] = s
        append(str(s))
    return "\n".join(out) + ("\n" if out else "")


def main():
    try:
        names = sorted(name for name in os.listdir("/input") if name.endswith(".in"))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", name[:-3] + ".out")
        with open(out_path, "w") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
