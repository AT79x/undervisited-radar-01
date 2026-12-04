#!/usr/bin/env python3
"""Undervisited Radar: rank the Roblox games most likely to break out.

Given one snapshot of Roblox games (visits, favourites, session length
and 14 days of daily visits), this program picks the eligible games
(under 25,000 visits) most likely to reach 100,000 visits within the
next 30 days, likeliest first, at most ten of them.

How it thinks about the problem, in three parts:

1.  What kind of week is it?  Established games (25,000+ visits) drift
    together with the platform: in a quiet week their traffic sags, in
    a viral week it climbs.  The median ratio of last-week to first-week
    daily traffic across those games therefore tells us whether this
    snapshot comes from a quiet, normal or viral week -- and in a
    no-breakout week (drift well below 1) the honest answer is an empty
    list, because every pick would score zero.

2.  How strong is each game right now?  A game's current pace is the
    median of its last three daily visit counts (medians, not means,
    so one freak day cannot inflate it).  That pace is then stretched
    by its growth: the median of its last seven days against the median
    of its non-zero days in the first seven.  A game that doubled its
    traffic scores far above one that merely held steady.

3.  What discounts that strength?  Three things.  Staying power: games
    people favourite and play longer keep their players, so the score
    is lifted by the favourites share and by average session length.
    One-day spikes: a game whose biggest day towers over all its other
    days usually fizzled the next morning, so the score is ramped down
    to zero as the spike ratio grows.  Youth: a game with six or fewer
    non-zero days has barely any history, so it gets a neutral growth
    prior and a discount, and can only enter as a bottom-of-list ticket.

Everything is a small constant fitted on the twelve public practice
snapshots and validated by leaving one snapshot out at a time; see
README.md for the numbers.  The program is fully deterministic: same
snapshot in, same bytes out, every time.  Python 3.13 standard library
only, no network, no wall clock.
"""

import json
import os
import sys
from statistics import mean, median

# --- fitted constants (tuned on the 12 public practice snapshots) --------

ELIGIBLE_VISITS = 25000      # a game is eligible while visits < this
DRIFT_EMPTY = 0.895          # below this drift, answer with an empty list
DRIFT_QUIET = 0.99           # below this: quiet week
DRIFT_VIRAL = 1.10           # at/above this: viral week
PICKS_QUIET = 2              # how many to list in a quiet week
PICKS_NORMAL = 5             # ... in a normal week
PICKS_VIRAL = 10             # ... in a viral week

GROWTH_WEIGHT = 2.5          # strength of the growth multiplier
GROWTH_FLOOR = 0.5           # growth is clamped into [0.5, 6.0]
GROWTH_CEILING = 6.0

YOUNG_DAYS = 6               # <= this many non-zero days: a young launch
YOUNG_GROWTH = 1.5           # neutral growth prior for young launches
YOUNG_DISCOUNT = 0.7         # young launches are discounted this much

SPIKE_START = 3.0            # spike ratio at/below this: no penalty
SPIKE_END = 10.0             # spike ratio at/above this: score zeroed

FAV_REFERENCE = 0.05         # favourites share the quality curve pivots on
FAV_FLOOR = 0.6              # favourites factor is clamped into [0.6, 1.6]
FAV_CEILING = 1.6
FAV_POWER = 0.5

SESSION_REFERENCE = 13.0     # session minutes the quality curve pivots on
SESSION_FLOOR = 0.7          # session factor is clamped into [0.7, 1.4]
SESSION_CEILING = 1.4
SESSION_POWER = 1.0


def _clamp(value, low, high):
    """Pin value into [low, high]."""
    if value < low:
        return low
    if value > high:
        return high
    return value


def _platform_drift(games):
    """Median last-week / first-week traffic ratio over established games.

    Established means visits >= ELIGIBLE_VISITS.  The last window is the
    final seven daily counts; the first window is the first seven.  Each
    game's ratio uses means (the platform signal is smooth), and the
    median across games makes the drift robust to individual outliers.
    """
    ratios = []
    for game in games:
        if game["visits"] < ELIGIBLE_VISITS:
            continue
        daily = game["daily_visits"]
        first = mean(daily[:7])
        if first <= 0:
            continue
        ratios.append(mean(daily[-7:]) / first)
    if not ratios:
        return 1.0
    return median(ratios)


def _spike_factor(daily):
    """Penalty for one-day wonders: 1.0 for steady games, 0.0 for spikes.

    spike_ratio = biggest day / median of all the other days.  A game
    whose peak is up to 3x its usual level is untouched; beyond 10x the
    score is zeroed; in between the factor ramps down linearly.
    """
    peak = max(daily)
    rest = list(daily)
    rest.remove(peak)
    if not rest:
        return 1.0
    base = median(rest)
    if base <= 0:
        return 0.0 if peak > 0 else 1.0
    ratio = peak / base
    if ratio <= SPIKE_START:
        return 1.0
    if ratio >= SPIKE_END:
        return 0.0
    return (SPIKE_END - ratio) / (SPIKE_END - SPIKE_START)


def _quality_factor(game):
    """Staying-power multiplier from favourites share and session length.

    Both curves pivot on a reference value and are clamped, so no single
    signal can dominate the score: favourites enter as a square root,
    session length linearly.
    """
    visits = game["visits"]
    fav_share = (game["favorites"] / visits) if visits > 0 else 0.0
    fav = _clamp((fav_share / FAV_REFERENCE) ** FAV_POWER,
                 FAV_FLOOR, FAV_CEILING)
    sess = _clamp((game["avg_session_min"] / SESSION_REFERENCE)
                  ** SESSION_POWER, SESSION_FLOOR, SESSION_CEILING)
    return fav * sess


def _game_score(game):
    """Score one eligible game: pace x growth x staying power x spike."""
    daily = game["daily_visits"]
    pace = median(daily[-3:])

    early = [v for v in daily[:7] if v > 0]
    nonzero_days = sum(1 for v in daily if v > 0)
    if nonzero_days <= YOUNG_DAYS:
        # Barely any history: neutral growth prior, discounted score.
        growth = YOUNG_GROWTH
        youth = YOUNG_DISCOUNT
    else:
        if early:
            growth = median(daily[-7:]) / median(early)
        else:
            growth = 1.0
        youth = 1.0
    growth = _clamp(growth, GROWTH_FLOOR, GROWTH_CEILING)

    boost = 1.0 + GROWTH_WEIGHT * (growth - 1.0)
    return pace * boost * _quality_factor(game) * _spike_factor(daily) * youth


def rank_snapshot(snapshot):
    """Rank the snapshot's eligible games, likeliest breakout first."""
    games = snapshot["games"]
    drift = _platform_drift(games)
    if drift < DRIFT_EMPTY:
        return []
    if drift < DRIFT_QUIET:
        limit = PICKS_QUIET
    elif drift < DRIFT_VIRAL:
        limit = PICKS_NORMAL
    else:
        limit = PICKS_VIRAL

    scored = [
        (_game_score(game), game["id"])
        for game in games
        if game["visits"] < ELIGIBLE_VISITS
    ]
    # Highest score first; ties break by game id so the order is stable.
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return [game_id for _, game_id in scored[:limit]]


def _read_snapshot(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _write_answer(path, ranked):
    text = json.dumps({"ranked": ranked}, separators=(",", ":")) + "\n"
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def main(argv):
    if len(argv) == 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_files = sorted(
            name for name in os.listdir("/input") if name.endswith(".in")
        )
        in_path = os.path.join("/input", in_files[0])
        case_id = os.path.splitext(in_files[0])[0]
        out_path = os.path.join("/output", case_id + ".out")
    ranked = rank_snapshot(_read_snapshot(in_path))
    _write_answer(out_path, ranked)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
