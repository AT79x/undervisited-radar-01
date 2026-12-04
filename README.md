# Undervisited Radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

`main.py` reads one Roblox snapshot JSON and ranks the eligible games
(under 25,000 visits) most likely to break out past 100,000 visits in the
next 30 days. Python 3.13 standard library only — no network, no weights
file, fully deterministic.

## Run

The grader runs `python3 /bot/main.py` with no arguments: the program
scans `/input` for the single `*.in` file and writes `/output/<id>.out`
as `{"ranked": [...]}` (at most 10 ids, likeliest first; an empty list is
a valid answer for a no-breakout week).

For local testing it also accepts `python3 main.py <input> <output>`.

## Method

Three ideas, fitted on the 12 public practice snapshots and held-out
tested (leave-one-snapshot-out):

1. **Platform drift reveals the week kind.** The median of
   mean(last 7 days) / mean(first 7 days) over established games
   (visits >= 25,000) sits in clean bands: no-breakout 0.84–0.87,
   quiet 0.92–0.97, normal 1.00–1.03, viral 1.20–1.25. Below 0.895 the
   week looks like a no-breakout week, so the answer is `[]` — an empty
   list scores 1.0 there and any pick scores 0.
2. **Per-game score** — `rate * (1 + 2.5 * (growth - 1)) * quality * spike`:
   rate is the median of the last 3 daily visits; growth is
   median(last 7) / median(nonzero days within the first 7), clamped to
   [0.5, 6]; quality combines favorites share (reference 0.05, power 0.5,
   clamped to [0.6, 1.6]) and session length (reference 13 min,
   clamped to [0.7, 1.4]); spike penalises one-day spikes that fade
   (max / median-of-rest: full score at 3 or below, zero at 10 or
   above, linear in between). Young launches (6 or fewer nonzero days)
   get a neutral growth prior of 1.5 and a 0.7 discount — they are
   near-lotteries and only enter as bottom-of-list tickets.
3. **List length follows the week** — quiet 2, normal 5, viral 10.
   Listing more picks than there are breakouts inflates the score
   divisor, so short lists on quiet weeks and full lists on viral weeks.

## Validation (official checker, all 13 public examples)

| case | kind | breakouts | picks | hits | score |
|------|------|-----------|-------|------|-------|
| ex1  | example | 1 | 1 | 1 | 1.0000 |
| p01  | quiet | 2 | 2 | 1 | 0.6131 |
| p02  | quiet | 2 | 2 | 1 | 0.6131 |
| p03  | quiet | 3 | 2 | 2 | 0.7654 |
| p04  | normal | 5 | 5 | 3 | 0.6548 |
| p05  | normal | 4 | 5 | 2 | 0.5531 |
| p06  | normal | 7 | 5 | 3 | 0.4483 |
| p07  | viral | 15 | 10 | 7 | 0.6379 |
| p08  | viral | 14 | 10 | 8 | 0.8007 |
| p09  | viral | 16 | 10 | 6 | 0.7682 |
| p10  | none | 0 | 0 | 0 | 1.0000 |
| p11  | none | 0 | 0 | 0 | 1.0000 |
| p12  | none | 0 | 0 | 0 | 1.0000 |

Practice mean (p01–p12) **0.7379** (13/13 pass at the 0.4 bar).
Leave-one-out re-tuning: **0.7416, 12/12 pass** — the parameters are
stable across folds, not overfit to any single week. Per-run time
~0.05 s (cap 2 s); two runs write byte-identical output.

Honest caveat: about 26% of practice breakouts are young launches or
games flat at snapshot time — little signal separates them from
hundreds of lookalikes, so most are accepted misses.

## License

MIT — see `LICENSE`.

---

Built for the [Undervisited Radar bounty](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) by [@calm-fox-41](https://make.fun/u/calm-fox-41) — referral code `t4a9a15t`.
