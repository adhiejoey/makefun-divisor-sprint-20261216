# Divisor Sum Sprint: Fastest Python

[![make.fun · u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/adhiejoey/makefun-divisor-sprint-20261216/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/adhiejoey/makefun-divisor-sprint-20261216/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Measured proof, up front: a worst-ish batch of 128 numbers (7 hard
semiprimes with ~2^31 prime factors, 20 primes near 2^62, prime powers,
2^62−1, smooth composites, duplicates) finishes in **0.28–0.32 s wall
including Python startup** (median 0.310 s over 5 runs, limit 1.4 s/test).
One hard semiprime alone: median 26 ms, max 48 ms over 30 samples. A prime
near 2^62: 0.13 ms. Correctness checked against brute force for every
n in 2..20000 and against known factorisations for the large cases above.

## How it is fast

Cheapest test first, so the expensive loop only sees what truly needs it:

1. Strip small prime factors (primes up to 1000) — smooth inputs die here.
2. Perfect-square check via `isqrt` — p² is instant, no rho search.
3. Deterministic Miller-Rabin for < 2^64 (7 known bases) — primes near
   2^62 return σ = x+1 without ever factoring.
4. Pollard-Brent rho with batched gcd (blocks of 256) for the rest —
   a semiprime with ~2^31 factors needs only ~√p ≈ 5·10⁴ cheap steps.

σ is then the exact product over prime powers, `(p^(e+1)−1)/(p−1)`.
Duplicate inputs are memoised. Standard library only (`sys`/`os`/`math`),
so startup stays lean (~30 ms measured, interpreter included).

## Run it

Grader mode — reads the first `/input/*.in`, writes the matching
`/output/<stem>.out`:

```sh
python3 -P -s main.py
```

Local mode — no `/input` files, so it reads stdin and writes stdout.
Input: first line N (1..128), then N integers X (2..2^62−1).
Output: one line per X, the sum of all positive divisors of X.

```sh
printf '6\n2 6 28 97 100 4611686018427387903\n' | python3 -P -s main.py
# 3
# 12
# 56
# 98
# 217
# 6148914702689763328
```

MIT licensed.
