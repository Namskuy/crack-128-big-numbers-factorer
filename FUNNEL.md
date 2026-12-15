# Funnel — Crack 128 Big Numbers: Fastest Python Factorer

Bismillah. Builder funnel, 2026-12-15. Antigravity quota was exhausted
(429 RESOURCE_EXHAUSTED, reset ~157h), so there is **no Antigravity
verdict** for this entry; selection was by benchmark against a
reference-style control, the brief/rules, and simulated hidden-like
tests. Recorded honestly per LESSONS §14.

## Control

Reference-style implementation built separately (bench/control.py):
trial division by primes < 1000 inside the primality test, Miller-Rabin
with the 7 Sinclair bases for every size, plain Pollard-Brent with
batch GCD every 128 steps, recursive factoring, no caching, no
perfect-power shortcut. This mirrors the reference described in the
rules (trial primes<1000 + MR 7 bases + Brent gcd/128).

## Variants tried (kept only what benchmarks proved)

- **Primorial batch-GCD gate** (kept, bound 1000): one gcd against the
  product of odd primes < 1000 replaces per-prime trial division.
  Gate bounds 500 / 1000 / 2000 / 5000 / 10000 were benchmarked on the
  dev examples plus simulated tests; 1000 was fastest overall
  (larger gates cost more gcd time on every number than they save on
  the few with a factor in range; 500 misses too many small factors).
  Micro: gcd vs primorial-1000 for 128 numbers 0.18ms vs 0.44ms for
  the trial-division loop; primorial-10000 gcd alone 1.5ms/128.
- **Tiered deterministic Miller-Rabin** (kept): proven base sets by
  size — (31,73) below 9,080,191; (2,7,61) below 4,759,123,141;
  (2,3,5,7,11) below 2,152,302,898,747; first 7 primes below
  341,550,071,728,321; Sinclair 7 bases above that (deterministic
  < 2^64). Never fewer/unproven bases: the hidden pack deliberately
  includes strong pseudoprimes to small base sets and Carmichael
  numbers. Remainder < 1000^2 after the gate is prime with no MR at all.
- **Unrolled Pollard-Brent** (kept): batch GCD 128 (128 beat 64/256/
  512/1024), inner loops unrolled x4, batch product q reduced mod n
  every 4 steps instead of every step, block size doubling from r=8.
  Block growth x1.5 looked better on isolated semiprimes but was
  slower on the dev+simulated mix, so it was rejected. Merged
  advance+batch Brent, math.prod batch accumulation, and delayed-mod
  squaring were all slower and rejected.
- **Batch rho modulo the product of several composites** (rejected):
  one Python loop serving 4-16 semiprimes was consistently slower
  than factoring individually (big-modulus mulmod cost plus
  max-steps instead of mean-steps), e.g. 8x 2^28 semiprimes
  50.1ms batch vs 43.4ms individual.
- **Pollard p-1** (rejected): stage-1 pow with B=100 already costs
  ~0.3ms per number locally for a tiny smooth-order probability;
  B=1000 costs ~2ms. Not competitive against rho here.
- **Perfect-square shortcut** (kept): isqrt check before rho; prime
  squares (incl. > 2^28) split instantly instead of a rho walk.
- Powers of two stripped via (n & -n).bit_length(); duplicate inputs
  cached; imports limited to os + math; single joined write.

## Benchmarks (local Python 3.12, grader is 3.13; shared CPU, medians)

In-process factor time, interleaved, median of 9 (startup excluded):

| set | control | ours v1 | ours v2 (final) |
|---|---|---|---|
| dev (ex1+ex2+p1+p2) | 191.8ms | 161.3ms | **158.2ms** |
| simulated hidden mix (12 tests) | 884.6ms | 790.6ms | **759.1ms** |

Subprocess wall time, `python3 -P -s`, median of 9, dev set total:
control 302.5ms, ours 271.7ms. A do-nothing program takes ~26ms per
run locally, so net-of-null dev CPU is roughly ours ~168ms vs control
~199ms locally (~16% less). Leaderboard calibration at build time:
dev rank 1 was 250000us net, ranks 3-5 280000us, rank 10 320000us
(10ms tick) — gaps are one tick, hence the micro-optimizations above.
Grader CPU speed differs from local, so absolute numbers will move;
the control ratio is the evidence.

Simulated tests: 12 seeded tests generated per the rules mix
(small-prime x large, full-range, mid products, mostly primes incl.
2^61-1 and 2^62-57, near-top incl. 2^62-1, pseudoprimes/Carmichael,
N=1, prime powers, small, smooth incl. 2^61 and 3^39, uniform draws),
respecting the hard-number caps (~5/test with two factors > 2^28,
~11/test > 2^24). Ours beat control on the simulated total by ~14%
in-process and on every simulated category except noise-level ties.

## Exactness

- All 4 public examples byte-identical to the kit reference outputs.
- Independent verifier (factors multiply to X, non-decreasing, each
  factor prime by deterministic MR, 2 runs byte-identical) passed on
  the 4 examples, all 12 simulated tests, and a 24-number special set:
  2, 3, 4, 2047, 3215031751, 561, threshold pseudoprimes 9080191 /
  4759123141 / 2152302898747 / 341550071728321 / 3825123056546413051,
  2^62-1, 2^62-57, 2^61-1, 999999937^2, 1000000007x1000000009,
  duplicates (360, 999999937 twice), 3^39, 2^61, 4294967297.
- Deterministic everywhere: fixed rho seed/polynomial, restarts only
  to the next constant; no randomness, no network, stdlib only.

## Chosen design, concrete edge over control

Primorial batch-GCD gate + tiered deterministic MR + unrolled
Pollard-Brent (batch 128, q reduced every 4 steps) + isqrt shortcut +
duplicate cache. The dimension it beats the control on is CPU time at
equal exactness: ~17% less factor time on the dev set and ~14% less
on the simulated hidden mix, locally measured.

## Grader simulation

Parent-run before submit: read-only repo copy (dirs 0555, files 0444),
run as uid 65534 via setpriv, env only MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR / PATH, `python3 -P -s main.py` (local 3.12,
grader 3.13), all 4 public examples x 2 runs: exit 0 every run,
output byte-identical to kit reference and between the 2 runs
(ex1 sha 7a9df7ad24dc1ff8, ex2 7db02b8b14a4fd49, p1 12c919a60e78bbd4,
p2 1126bd8c61ca1345). GRADER_SIM PASS, re-run after the final
main.py micro-revision with the same result.
