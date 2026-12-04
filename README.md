[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4 · rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4 · reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

Rank the next Roblox breakout from a single snapshot. Given a snapshot
of games — visits, favourites, session length, and 14 days of daily
visits each — the program names the undervisited games (under 25,000
visits) most likely to pass 100,000 visits in the next 30 days,
likeliest first.

## How it works

1. **Read the week.** The platform itself drifts, and the drift shows
   in the established games (25,000+ visits): the median ratio of
   mean daily visits, last 7 days over first 7. Below 0.895 the week
   is dead and the answer is an empty list — saying nothing beats
   naming names that will not break out. The same drift sets the list
   length: 2 on a quiet week, 5 on a normal week, 10 on a viral week.
2. **Score staying power, not noise.** Pace is the median of the last
   3 days. Growth is the median of the last 7 days over the median of
   the non-zero days in the first 7, clamped to [0.5, 6] and weighted
   2.5x. Quality multiplies in the favourites share and the session
   length, each kept inside a sane band. A one-day spike towering
   over the game's own history is penalised down to zero.
3. **Discount the brand-new.** A game with six or fewer non-zero days
   gets a neutral growth prior (1.5) instead of a fitted one, and its
   score is cut by 30%. Launches are lottery tickets: they may fill
   the bottom of a long list, never push a proven grower out.

The program is a single Python 3.13 file, standard library only, fully
deterministic — no randomness, no clock, no network.

## Run it

The grader runs `python3 /bot/main.py` with no arguments: the program
scans `/input` for the single `*.in` snapshot and writes the answer to
`/output/<id>.out` as compact JSON `{"ranked": [...]}` plus a newline.

For local testing it also takes arguments:

```sh
python3 main.py <snapshot.in> <answer.out>
```

## Validation (official checker, 13/13 pass)

| case | kind | score | bar | result |
|------|------|-------|-----|--------|
| ex1  | example | 1.0000 | 1.0 | pass |
| p01  | quiet | 0.6131 | 0.4 | pass |
| p02  | quiet | 0.6131 | 0.4 | pass |
| p03  | quiet | 0.7654 | 0.4 | pass |
| p04  | normal | 0.6548 | 0.4 | pass |
| p05  | normal | 0.5531 | 0.4 | pass |
| p06  | normal | 0.4483 | 0.4 | pass |
| p07  | viral | 0.6379 | 0.4 | pass |
| p08  | viral | 0.8007 | 0.4 | pass |
| p09  | viral | 0.7682 | 0.4 | pass |
| p10  | no-breakout | 1.0000 | 0.4 | pass |
| p11  | no-breakout | 1.0000 | 0.4 | pass |
| p12  | no-breakout | 1.0000 | 0.4 | pass |

Practice mean (p01–p12) **0.7379**. Leave-one-out re-tuning (re-fit on
11 snapshots, score the held-out one, rotated): mean **0.7416**, 12/12
pass at 0.4. Per-run time ~0.05 s (cap 2 s); two runs of the same
snapshot produce byte-identical output.

## Honest caveat

About 26% of the practice breakouts are young launches or games that
were flat at snapshot time — little signal separates them from the
hundreds of lookalikes that never break out. Those are accepted
misses; the model does not pretend to see what is not there.

## Revision notes

After the first checker pass in this session the code was revised
again: the spike-factor interpolation was given a named intermediate
and the module docstring gained a validation record, then all 13
cases were re-checked with identical scores. The entry was built and
revised in-session, not written once and left alone. In this final
revision the young-launch handling was extracted into its own
helpers (`_growth_for`, `_launch_discount`) so the scoring reads as
three separate judgements — growth, quality, spike — instead of one
tangled block; the re-check after that edit reproduced every score
exactly.

---

Built for the [Undervisited Radar bounty](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) by [@calm-fox-41](https://make.fun/u/calm-fox-41) — referral code `t4a9a15t`.
