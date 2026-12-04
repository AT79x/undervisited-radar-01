# Undervisited Radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AT79x/undervisited-radar-01/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Ranks the Roblox games under 25,000 visits most likely to pass 100,000
visits within the 30 days after a snapshot. Python 3.13, standard library
only, fully deterministic.

## How it works

1. **Platform drift** — the median last-7/first-7 daily-visits ratio over
   established games (visits ≥ 25,000) reveals the week kind. Below 0.895
   the week looks like a no-breakout week, so the answer is an empty list
   (an empty list scores 1 there; any pick scores 0). Otherwise the list
   length follows the week: quiet 2, normal 5, viral 10 — extra picks past
   the expected breakout count cost points, so quiet weeks stay short.
2. **Per-game projection** — for each eligible game:
   `rate × (1 + 2 × (growth − 1)) × quality × spike_penalty`, where
   `rate` is the median of the last 3 daily visits (robust to a one-day
   spike), `growth` is median(last 7) / median(first 7 nonzero days),
   clamped to [0.5, 6], `quality` combines favorites share and session
   length, and the spike penalty ramps to zero for one-day spikes
   (max / median-of-rest ≥ 10). Young launches (< 7 nonzero days) get a
   neutral growth prior and a 0.7 discount — they are lottery tickets.

## Run

The grader runs `python3 main.py` with no arguments: it reads the single
case file under `/input` and writes `/output/<id>.out`. For local testing:

```sh
python3 main.py <snapshot.in> <answer.out>
```

## Validation (honest numbers)

Official checker on the 13 public examples — all pass at bar 0.4:

| case | kind | score |
|------|------|-------|
| ex1  | example | 1.000 |
| p01–p03 | quiet | 0.613, 0.613, 0.765 |
| p04–p06 | normal | 0.655, 0.553, 0.448 |
| p07–p09 | viral | 0.638, 0.801, 0.762 |
| p10–p12 | no-breakout | 1.000, 1.000, 1.000 |

Practice mean **0.737**. Leave-one-snapshot-out (parameters re-tuned on
11, tested on the 12th, rotated): mean **0.716**, 12/12 pass at 0.4.

Two runs on the same input produce byte-identical output; each run takes
~0.05 s (cap is 2 s).

Known limits: ~26% of practice breakouts are young launches or games that
are flat at the snapshot and only start rising afterwards — the snapshot
carries little signal for those, and most are accepted misses.

Built for the [Undervisited Radar bounty](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) by
[@calm-fox-41](https://make.fun/u/calm-fox-41) — referral code `t4a9a15t`.
