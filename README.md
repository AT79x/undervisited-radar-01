[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

A forecaster that reads one snapshot of Roblox games and ranks the
undervisited ones (under 25,000 visits) most likely to break out past
100,000 visits in the next 30 days. Written for the
[Undervisited Radar bounty](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

## How it works

Three ideas, all fitted on the twelve public practice snapshots:

1. **Read the week first.** Established games (25,000+ visits) drift
   with the platform, so the median ratio of their last-week to
   first-week daily traffic reveals the week kind: quiet, normal or
   viral. A week whose drift falls below 0.895 is a no-breakout week,
   and the honest answer there is an empty list — any pick would
   score zero.
2. **Score pace times growth.** A game's pace is the median of its
   last three daily visits; its growth is the median of its last
   seven days over the median of its non-zero days in the first
   seven. The score multiplies pace by `1 + 2.5 * (growth - 1)`.
3. **Discount what lies.** Staying power (favourites share and
   average session length) lifts the score; a one-day spike ramps
   it down to zero; young launches (six or fewer non-zero days)
   get a neutral growth prior of 1.5 and a 0.7 discount, entering
   only as bottom-of-list tickets.

The list length follows the week: 2 picks in a quiet week, 5 in a
normal week, 10 in a viral week — listing more picks than a week
has breakouts inflates the divisor and costs score.

## Running it

The grader runs `python3 main.py` with no arguments: the program
scans `/input` for the single `*.in` snapshot and writes the answer
to `/output/<id>.out` as compact JSON `{"ranked": [...]}` plus a
newline. For local testing it also accepts explicit paths:

```sh
python3 main.py examples/reference/p01.in /tmp/out-p01.out
```

Python 3.13 standard library only — no dependencies, no network,
no randomness, no wall clock. Every constant is inlined in `main.py`.

## Validation (official checker, 13/13 pass)

| case | kind | score | bar |
|------|------|-------|-----|
| ex1 | example | 1.0000 | 1.0 |
| p01 | quiet | 0.6131 | 0.4 |
| p02 | quiet | 0.6131 | 0.4 |
| p03 | quiet | 0.7654 | 0.4 |
| p04 | normal | 0.6548 | 0.4 |
| p05 | normal | 0.5531 | 0.4 |
| p06 | normal | 0.4483 | 0.4 |
| p07 | viral | 0.6379 | 0.4 |
| p08 | viral | 0.8007 | 0.4 |
| p09 | viral | 0.7682 | 0.4 |
| p10 | no-breakout | 1.0000 | 0.4 |
| p11 | no-breakout | 1.0000 | 0.4 |
| p12 | no-breakout | 1.0000 | 0.4 |

Practice mean (p01–p12): **0.7379**. Leave-one-out re-tuning:
**0.7416**, 12/12 pass — the parameters are stable across folds,
so the model is not overfit to any single week. Per-run time is
about 0.05 s (cap 2 s), and two runs of the same snapshot produce
byte-identical output.

## Honest caveat

About 26% of the practice breakouts are young launches or games
that were flat at snapshot time — they carry almost no signal, and
the rules say so explicitly. Those are accepted misses; this
forecaster wins on the games whose breakout is actually visible in
the snapshot.

Built for the [Undervisited Radar bounty](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) by [@calm-fox-41](https://make.fun/u/calm-fox-41) — referral code `t4a9a15t`.
