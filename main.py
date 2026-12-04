#!/usr/bin/env python3
"""Undervisited Radar: rank the next Roblox breakout from a snapshot.

Reads one snapshot JSON (games with 14 daily visit counts) and writes a
ranked list of at most 10 eligible game ids (visits < 25000) most likely
to pass 100,000 visits within the 30 days after the snapshot.

Method (fitted on the 12 public practice snapshots, held-out tested):
- Platform drift over established games reveals the week kind; below
  0.895 the week looks like a no-breakout week, so the answer is [].
- Per-game score: rate * (1 + 2.5 * (growth - 1)) * quality * spike,
  where rate is the median of the last 3 daily visits, growth is
  median(last 7) / median(nonzero days within the first 7) clamped to
  [0.5, 6], quality combines favorites share and session length, and
  spike penalises one-day spikes that fade.
- List length follows the week: quiet 2, normal 5, viral 10.

Deterministic: no randomness, no wall clock, explicit sort key.
Python 3.13 standard library only.
"""

import json
import os
import statistics
import sys

EMPTY_DRIFT = 0.895
QUIET_DRIFT = 0.99
VIRAL_DRIFT = 1.10
N_QUIET = 2
N_NORMAL = 5
N_VIRAL = 10
GROWTH_W = 2.5
GROWTH_FLOOR = 0.5
GROWTH_CAP = 6.0
YOUNG_GROWTH = 1.5
YOUNG_MULT = 0.7
YOUNG_NZ = 6
SPIKE_LO = 3.0
SPIKE_HI = 10.0
FAV_REF = 0.05
FAV_LO = 0.6
FAV_CAP = 1.6
FAV_POW = 0.5
SESS_REF = 13.0
SESS_LO = 0.7
SESS_CAP = 1.4
SESS_POW = 1.0
ELIGIBLE_VISITS = 25000


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def platform_drift(games):
    """Median over established games of mean(last 7) / mean(first 7)."""
    ratios = []
    for game in games:
        if game["visits"] < ELIGIBLE_VISITS:
            continue
        daily = game["daily_visits"]
        first_mean = sum(daily[:7]) / 7.0
        last_mean = sum(daily[-7:]) / 7.0
        if first_mean > 0:
            ratios.append(last_mean / first_mean)
    if not ratios:
        return 1.0
    return statistics.median(ratios)


def score_game(game):
    daily = game["daily_visits"]
    nz = sum(1 for v in daily if v > 0)
    rate = statistics.median(daily[-3:])
    if nz <= YOUNG_NZ:
        growth = YOUNG_GROWTH
        young = True
    else:
        first7_nonzero = [v for v in daily[:7] if v > 0]
        base = statistics.median(first7_nonzero) if first7_nonzero else 0.0
        if base > 0:
            growth = statistics.median(daily[-7:]) / base
        else:
            growth = YOUNG_GROWTH
        young = False
    growth = clamp(growth, GROWTH_FLOOR, GROWTH_CAP)
    visits = game["visits"]
    fav_ratio = game["favorites"] / visits if visits > 0 else 0.0
    fav = clamp((fav_ratio / FAV_REF) ** FAV_POW, FAV_LO, FAV_CAP)
    sess = clamp((game["avg_session_min"] / SESS_REF) ** SESS_POW,
                 SESS_LO, SESS_CAP)
    quality = fav * sess
    peak = max(daily)
    rest = list(daily)
    rest.remove(peak)
    med_rest = statistics.median(rest) if rest else 0.0
    if med_rest > 0:
        spike_ratio = peak / med_rest
    elif peak > 0:
        spike_ratio = float("inf")
    else:
        spike_ratio = 1.0
    if spike_ratio <= SPIKE_LO:
        spike = 1.0
    elif spike_ratio >= SPIKE_HI:
        spike = 0.0
    else:
        spike = (SPIKE_HI - spike_ratio) / (SPIKE_HI - SPIKE_LO)
    score = rate * (1.0 + GROWTH_W * (growth - 1.0)) * quality * spike
    if young:
        score *= YOUNG_MULT
    return score


def rank(snapshot):
    games = snapshot["games"]
    drift = platform_drift(games)
    if drift < EMPTY_DRIFT:
        return []
    if drift < QUIET_DRIFT:
        limit = N_QUIET
    elif drift < VIRAL_DRIFT:
        limit = N_NORMAL
    else:
        limit = N_VIRAL
    scored = []
    for game in games:
        if game["visits"] >= ELIGIBLE_VISITS:
            continue
        scored.append((score_game(game), game["id"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [game_id for _, game_id in scored[:limit]]


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_files = sorted(f for f in os.listdir("/input")
                          if f.endswith(".in"))
        in_path = os.path.join("/input", in_files[0])
        case_id = in_files[0][:-3]
        out_path = os.path.join("/output", case_id + ".out")
    with open(in_path, "r", encoding="utf-8") as fh:
        snapshot = json.load(fh)
    ranked = rank(snapshot)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"ranked": ranked},
                            separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
