# Crack 128 Big Numbers: Fastest Python Factorer

![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)
![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Namskuy/crack-128-big-numbers-factorer/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Namskuy/crack-128-big-numbers-factorer/reward.svg)

Entry for the make.fun bounty
[Crack 128 Big Numbers: Fastest Python Factorer](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb):
factor up to 128 integers below 2^62 into primes, in pure Python
(standard library only), as fast as possible.

## How it works

`main.py` reads the single `<id>.in` file from `MAKEFUN_INPUT_DIR`
(fallback `/input`) and writes prime factors, non-decreasing with
multiplicity, to `<id>.out` in `MAKEFUN_OUTPUT_DIR` (fallback `/output`).

The factorer combines:

- **Primorial batch-GCD gate** — one `math.gcd` against the product of
  all odd primes below 1000 strips every small factor at once, instead
  of trial-dividing by 167 primes per number.
- **Tiered deterministic Miller-Rabin** — proven base sets per size
  tier, ending with the 7-base Sinclair set that is deterministic for
  all n < 2^64, so strong pseudoprimes and Carmichael numbers are
  judged correctly.
- **Unrolled Pollard-Brent rho** — batch GCD every 128 steps, inner
  loops unrolled x4 with the batch product reduced mod n every 4 steps,
  deterministic seed and polynomial restarts, so both graded runs are
  byte-identical.
- Perfect-square shortcut via `math.isqrt`, powers of two stripped by
  bit tricks, duplicate inputs cached, minimal imports (`os`, `math`).

See `FUNNEL.md` for the variants benchmarked and the measurements
behind these choices.
