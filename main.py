#!/usr/bin/env python3
"""Undervisited Radar: rank the Roblox games most likely to break out.

Reads one snapshot JSON from /input/<id>.in and writes {"ranked": [...]} to
/output/<id>.out. Pure Python 3.13 stdlib, fully deterministic (no randomness,
no wall clock), runs in milliseconds on ~340 games.

Method (fitted on the 12 public practice snapshots, leave-one-out validated):
  * Platform drift: the median last-7/first-7 daily-visits ratio over
    established games (visits >= 25,000) reveals the week kind. Drift below
    0.895 means a no-breakout week -> emit nothing (an empty list scores 1
    there and any pick scores 0). Drift < 0.99 is a quiet week (list 2),
    < 1.10 a normal week (list 5), otherwise a viral week (list 10).
  * Per eligible game (< 25,000 visits) a projected-30-day score:
      rate    = median of the last 3 daily visits (robust to a one-day spike)
      growth  = median(last 7) / median(first 7 nonzero days), clamped to
                [0.5, 6]  (sustained growth; a single spike cannot fake it)
      spike   = max daily / median of the rest; penalty ramps from 1 at
                spike <= 3 down to 0 at spike >= 10 (one-day spikes fade)
      quality = (favorites/visits / 0.05)^0.5, clamped [0.6, 1.6], times
                (avg_session_min / 13)^1.0, clamped [0.7, 1.4]
      score   = rate * (1 + 2 * (growth - 1)) * quality * spike_penalty
    Games with fewer than 7 nonzero days are young launches: growth is
    unknowable from a few days, so they get a neutral prior (1.5) and a 0.7
    discount -- they only enter as bottom-of-list lottery tickets.
  * Picks are sorted by score (ties broken by game id) and cut to the
    week-kind list length. Extra picks past the expected breakout count
    cost points (they inflate the divisor), so short lists on quiet weeks.
"""
import json
import math
import os
import statistics
import sys

# --- fitted constants (practice snapshots p01-p12, leave-one-out mean 0.716) ---
EMPTY_DRIFT = 0.895    # below this drift: no-breakout week -> empty list
QUIET_DRIFT = 0.99     # below this: quiet week -> 2 picks
VIRAL_DRIFT = 1.10     # at/above this: viral week -> 10 picks
N_QUIET = 2
N_NORMAL = 5
N_VIRAL = 10
GROWTH_W = 2.0         # weight of (growth - 1) in the projection
GROWTH_CAP = 6.0
YOUNG_GROWTH = 1.5     # prior for games with < 7 nonzero days
YOUNG_MULT = 0.7       # discount for young launches
SPIKE_LO = 3.0         # spike penalty: full score at or below this
SPIKE_HI = 10.0        # spike penalty: zero score at or above this
FAV_REF = 0.05
FAV_LO = 0.6
FAV_CAP = 1.6
FAV_POW = 0.5
SESS_REF = 13.0
SESS_LO = 0.7
SESS_CAP = 1.4
SESS_POW = 1.0


def median(xs):
    return statistics.median(xs) if xs else 0.0


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def drift(snap):
    """Median last-7/first-7 mean ratio over established games."""
    vals = []
    for g in snap["games"]:
        if g["visits"] < 25000:
            continue
        d = g["daily_visits"]
        first = sum(d[:7]) / 7.0
        if first > 0:
            vals.append((sum(d[-7:]) / 7.0) / first)
    return statistics.median(vals) if vals else 1.0


def game_score(g):
    d = g["daily_visits"]
    nz = [x for x in d if x > 0]
    nzn = len(nz)
    if nzn == 0:
        return -1.0
    rate = median(d[-3:])
    if rate <= 0:
        return -1.0
    if nzn < 7:
        growth = YOUNG_GROWTH
    else:
        first7 = median([x for x in d[:7] if x > 0])
        growth = (median(d[-7:]) / first7) if first7 > 0 else 0.0
    growth = clamp(growth, 0.5, GROWTH_CAP)
    ordered = sorted(d)
    rest = median(ordered[:-1]) if len(ordered) > 1 else 0.0
    spike = (max(d) / rest) if rest > 0 else (99.0 if max(d) > 0 else 0.0)
    if spike <= SPIKE_LO:
        sp = 1.0
    elif spike >= SPIKE_HI:
        sp = 0.0
    else:
        sp = (SPIKE_HI - spike) / (SPIKE_HI - SPIKE_LO)
    fav = g["favorites"] / max(1, g["visits"])
    sess = g["avg_session_min"]
    qfav = clamp(fav / FAV_REF, FAV_LO, FAV_CAP) ** FAV_POW
    qsess = clamp(sess / SESS_REF, SESS_LO, SESS_CAP) ** SESS_POW
    score = rate * (1.0 + GROWTH_W * (growth - 1.0)) * qfav * qsess * sp
    if nzn < 7:
        score *= YOUNG_MULT
    return score


def rank(snap):
    dr = drift(snap)
    if dr < EMPTY_DRIFT:
        return []
    cands = []
    for g in snap["games"]:
        if g["visits"] >= 25000:
            continue
        s = game_score(g)
        if s > 0:
            cands.append((s, g["id"]))
    cands.sort(key=lambda t: (-t[0], t[1]))
    if dr < QUIET_DRIFT:
        n = N_QUIET
    elif dr < VIRAL_DRIFT:
        n = N_NORMAL
    else:
        n = N_VIRAL
    return [gid for _, gid in cands[:n]]


def find_paths():
    """How the entry learns its paths: argv wins (local testing), otherwise
    the single case file mounted read-only under /input, answered at /output.
    The grader runs `python3 /bot/main.py` with no arguments, stdin closed,
    exactly one <id>.in under /input."""
    if len(sys.argv) >= 3:
        return sys.argv[1], sys.argv[2]
    names = sorted(
        n for n in os.listdir("/input") if n.endswith(".in")
    ) if os.path.isdir("/input") else []
    if not names:
        return None, None
    case = names[0]
    return os.path.join("/input", case), os.path.join(
        "/output", case[:-3] + ".out")


def main():
    in_path, out_path = find_paths()
    if in_path is None:
        return 0
    with open(in_path, "r", encoding="utf-8") as f:
        snap = json.load(f)
    picks = rank(snap)
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": picks}, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
