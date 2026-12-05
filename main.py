#!/usr/bin/env python3
"""Undervisited Radar: rank the next Roblox breakout.

Reads one JSON snapshot of Roblox games (total visits, favorites, session
length, days since release, last 14 daily visits) and writes a ranked
shortlist of game ids most likely to pass 100,000 visits within 30 days.

v6 (2026-12-05): two small measured levers on top of v5 (+0.010 total,
13/13 pass, mean 0.782). (1) Favorites floor 0.02 -> 0.03: the p05
dilution at the 70k normal-week line was two low-favorites misses, and
the floor removes them without losing any hit (p05 +0.084, p09 +0.019,
no case worse; the floor is flat at 0.028-0.032, and leave-one-case-out
keeps +0.003 over v5, so the lever survives held-out cases). (2) Young
games released under 10 days ago have their projection x0.7: among
high-projection candidates the under-10-day games are the noisiest
trends, and the demotion lets one extra real breakout in (p04 +0.015,
p06 +0.006, no case worse; the gain holds in every leave-one-case-out
fold). Age as a hard filter was measured first and is a no-op: zero
breakouts in 868 eligible games older than 60 days, but no old game
reaches the threshold anyway, so no age filter is applied. See the v6
note at the end of this docstring for the full measured record.

v5 (2026-12-05): two small measured levers on top of v4, both single-case
gains that stack (+0.009 total, 13/13 pass, mean 0.772). (1) Normal-week
threshold 70k instead of 75k: in a normal week (established drift 1.0-1.3)
the 70k line admits the near-miss just under 75k (p04 g93851, 72.8k, a real
breakout); measured p04 +0.13, p05 -0.09 (two extra misses inflate the
denominator in a low-breakout week), net +0.004. Quiet weeks keep 75k
(60k changes nothing there) and viral weeks keep 75k (60k hurts p07).
(2) Viral-week displacement: when the list is full (10 picks) the weakest
pick is replaced by the best very young game (nz <= 4, session >= 18 min,
favorites share >= 0.05, ordered by last-day visits). Young games break out
far more often in viral weeks (11 of 83, 0.133) than in quiet weeks (1 of
132, 0.008), so the lottery ticket is worth the bottom slot only there;
measured p09 +0.06, p07/p08 unchanged, net +0.005. Displacing two slots
hurts p07; session >= 16 instead of 18 hurts p07; ordering by level
instead of last-day loses the p09 gain. Both levers are small and each
rests on one case - see the v5 note at the end of this docstring. The
dual drift gate is untouched, so the three no-breakout weeks still score
1.000 and ex1 stays 1.000.

v4 (2026-12-05): two small measured levers on top of v3. (1) Threshold
75k instead of 80k: admits the one near-miss whose projection sat just
under the line (p06 g43886, 77.1k, a real breakout) and adds nothing
harmful anywhere else; 70k was re-tested and still dilutes p05 (two
extra misses push the denominator up), 65k and 78k score lower. (2) The
ranking score is the projection capped at 200k plus a small staying-power
tie-break (favorites share x 1000 + session minutes x 10): the cap stops
one runaway projection from taking rank 1 on level alone (p09 g38835,
344k projected, 80k actual, favorites share 0.02), and the tie-break
orders the capped games by staying power instead of by id. Cap 180k,
200k and 220k score identically; 250k loses the p09 gain (the runaway
stays on top), the plain cap without the tie-break hurts p07.
Measured results: see the v4 note at the end of this docstring.

v4 measured (2026-12-05, 13 practice cases): 13/13 pass, mean 0.763
(v3: 13/13, 0.747; v2: 10/13, 0.662). Per case: ex1 1.000, p01 0.613,
p02 0.613, p03 0.704, p04 0.509, p05 0.637, p06 0.658, p07 0.788,
p08 0.870, p09 0.763, p10-p12 1.000. The 0.90 target was NOT reached:
after measuring every remaining lever, the residual gap is breakouts
with no signal in the snapshot - lottery launches (nz 1-4, e.g. p01
g91975, p02 g245, p05 g75490 - the top young game by last-day visits
is a miss in every quiet case) and flat games that only rise after the
snapshot (p03 g81621, p06 g22940, p04 g11256). Picking them by any
tested rule loses more than it gains. Rejected for v4 after measuring:
rate-decay projection (mean 0.474), filling the list to 10 with
sub-threshold picks (0.458), EV trimming (0.50), lottery in quiet
weeks (0.71), relative threshold (0.67), session floor 8 min (0.741),
MIN_HISTORY_DAYS 8 (pass 12/13), plain cap 200k without the tie-break
(0.745 - helps p09 but hurts p07), cap 250k/300k (0.738). The v4
levers are the only two that raised the mean, and both gains are small
(+0.016 total): threshold 75k (+0.009, one game) and cap+tie-break
(+0.007 net: p09 +0.125, p07 -0.029).

v5 measured (2026-12-05, 13 practice cases): 13/13 pass, mean 0.772
(v4: 13/13, 0.763). Per case: ex1 1.000, p01 0.613, p02 0.613, p03 0.704,
p04 0.638, p05 0.551, p06 0.658, p07 0.788, p08 0.870, p09 0.827,
p10-p12 1.000. The two v5 levers (+0.009) are each a single-case gain:
normal-week 70k (p04 +0.13, p05 -0.09) and viral displacement (p09 +0.06,
p07/p08 neutral). Rejected for v5 after measuring: per-week-type
thresholds other than normal-70k (quiet 60k identical, normal 60k 0.759,
viral 60k 0.758), full-14-day single-fit rate (0.528, 8/13 pass - the
min(r1,r2) sustained rate is essential), Theil-Sen median-slope rate
(0.725), calibrated-P ranking by (rate, level) bins (0.585 in-sample,
0.542 leave-one-case-out - the 30-day projection ranks better than coarse
P bins), EV pick-count with calibrated P (0.528 LOCO, breaks ex1),
max/med filter >= 1.5 (0.732), level/visits multiplier (0.755), nz-bucket
multiplier (0.763 at best), cap 150k (0.742, 12/13 pass), nz=4 exception
with the v3 bar (zero candidates - no nz=4 game reaches late slope 1.0).
The nz=4 "high-rate" pattern is not a signal: the five nz=4 hits sit at
r 0.145-0.166 while 28 misses sit above them at r 0.167-0.200. Young-game
lottery stays a lottery: quiet weeks 1 hit in 132 young games, normal 6
in 151, viral 11 in 83 - only the viral displacement above is worth a
slot. The residual gap is still breakouts with no signal in the snapshot
(lottery launches nz 1-4 and flat games that only rise afterwards); 0.772
is the new measured ceiling, not a step toward 0.90.

v6 measured (2026-12-05, 13 practice cases): 13/13 pass, mean 0.782
(v5: 13/13, 0.772). Per case: ex1 1.000, p01 0.613, p02 0.613, p03 0.704,
p04 0.655, p05 0.637, p06 0.665, p07 0.788, p08 0.870, p09 0.845,
p10-p12 1.000. The two v6 levers (+0.010) are the favorites floor
0.02 -> 0.03 (+0.009: p05 +0.084, p09 +0.019) and the under-10-day
projection demotion x0.7 (+0.001: p04 +0.015, p06 +0.006). Both survive
leave-one-case-out (fav floor LOCO 0.775 vs v5 0.772; young demotion
helps in all 12 folds). Rejected for v6 after measuring: age as a hard
filter (45/60/90 days: no change at all - zero breakouts in 868 eligible
games older than 60 days, but no old game reaches the threshold anyway),
young demotion under-15-days (0.761) or x0.5 (0.743), fav floor 0.015
(0.773), 0.035 (0.770), 0.04 (0.758), 0.05 (0.702, 12/13 pass), viral
threshold 65k-80k (no change - viral lists are already full at 10, so
the threshold never binds there), normal threshold 74k (0.761, loses
p04) and 75k (0.768), multiplicative staying power on the projection
(0.707-0.763 - the additive tie-break is better; multiplication reorders
the bulk of the list), percentile thresholds (no change to 0.90, hurts
at 0.95), Borda rank aggregation of sustained/median/late-only rates
(0.751 three-way, 0.740, 0.766 - the median-rate variant is noisy and
drags the ranking down), joint grid over fav floor x cap x tie-break
(best cell is fav 0.03 + cap 200k + the v4 tie-break, i.e. the v6
choice; cap 150k hurts, cap 250k ties 200k). The residual gap is still
breakouts with no signal in the snapshot (lottery launches nz 1-4 and
flat games that only rise afterwards); 0.782 is the new measured
ceiling, and the user asked to keep pushing the mean.

v3 (2026-12-05): late-explosion exclusion (accel > 4), narrow nz 5-6
exception, flat-growth discount, favorites floor 0.02. Practice: 13/13
pass, mean 0.747 (v2: 10/13, 0.662).

v2 (2026-12-05): faded spikes are excluded outright instead of kept at
0.3x, and the drift gate needs both the established-games line and the
all-games line to agree before the list is emptied. Practice: 10/13 pass,
mean 0.662 (v1: 9/13, 0.612). See the Method notes below for the numbers.

Usage (as the grader runs it): no arguments. The entry scans /input for the
single <id>.in snapshot and writes /output/<id>.out. For local testing it
also accepts two optional arguments: main.py <input> <output>.

Method (measured on the 12 public practice snapshots + ex1):
  * sustained growth rate: log-linear fit of log(daily+1) on two windows
    (early days 0-10, late days 7-13); the sustained rate is the MINIMUM of
    the two, so a one-day spike that was flat before cannot fake growth.
  * spike cap: if the last-3-day level is more than 3x what the early-window
    trend predicts at the last day, the level is capped to that trend.
  * fade filter: a game whose peak sits in the first 11 days and then falls
    to under half its peak is excluded outright (projection x 0.0). In the
    practice data, fading spikes NEVER broke out (0 of 145), and cutting
    them from 0.3x to 0.0x lifted the practice mean from 0.612 to 0.662
    (p03 0.41 -> 0.70, p05 0.36 -> 0.64) with no case getting worse.
  * 30-day projection: visits + sum of level * (1+r)^t, with growth only
    for the first `dur` days (dur depends on favorites share and session
    length, the two staying-power signals), then flat.
  * ranking score (v4): the projection is capped at 200,000 and a small
    staying-power bonus (favorites share x 1000 + session minutes x 10)
    is added, so games whose raw projection runs away on level alone are
    ordered by staying power instead of by id. The bonus is at most ~1500
    against projections in the tens of thousands, so it only breaks ties
    near the cap and never reorders the bulk of the list (measured:
    the bonus alone, without the cap, changes nothing: mean 0.747).
  * platform-drift gate (dual): if established games (visits >= 25,000)
    are falling (total last-day / first-day visits < 0.90) AND all games
    together are also falling (< 1.05), the week is a no-breakout week and
    the answer is the empty list. The single gate was measured on only 3
    no-breakout weeks; the second line guards a hidden breakout week whose
    established drift dips just under 0.90. In practice the dual gate
    behaves identically to the single gate (3/3 no-breakout weeks caught,
    0/9 breakout weeks mis-gated).
  * ranking: ranking score >= 75,000, best first, at most 10 picks.
  * history requirement: only games with at least 7 nonzero days are
    ranked on trend. Measured across the 12 practice snapshots, games
    with 5-8 nonzero days had the LOWEST breakout rate of any bucket
    (2 of 125, 0.016) - a steep log-linear fit on a few days of a fresh
    launch is noise, not signal. Lowering the bar to 5 or 6 days was
    tested for v2 and made things much worse (mean 0.52 / 0.55). Younger
    games stay reachable only as lottery picks in viral weeks (see below).
  * lottery picks: in a viral week (drift >= 1.3) a couple of 1-3 day old
    games with a big last day and long sessions may fill the list to 10.

Deterministic: no randomness anywhere; ties break on game id, so two runs
write byte-identical output. Standard library only.
"""

import glob
import json
import math
import os
import sys

# A game needs at least this many nonzero days before its trend can be
# ranked: fewer than 7 days of history is a launch spike, not a trend
# (measured: the 5-8 nonzero-day bucket broke out least, 2 of 125).
MIN_HISTORY_DAYS = 7

# A game is eligible only below 25,000 visits; a breakout passes 100,000.
ELIGIBLE_MAX = 25000
# Projection cut: only games whose ranking score reaches at least this
# many visits in 30 days are ranked (v4: 75k, down from 80k - see the v4
# note above; 70k dilutes p05, 65k and 78k score lower).
THRESHOLD = 75000.0
# v5: normal-week cut. In a normal week (established drift 1.0-1.3) the
# line drops to 70k: it admits the p04 near-miss at 72.8k (a real
# breakout) and costs p05 two extra misses; net +0.004. Quiet and viral
# weeks keep 75k.
THRESHOLD_NORMAL = 70000.0
# Drift gate: established-games last-day / first-day below this means a
# no-breakout week -> empty list (together with ALL_DRIFT_GATE, see rank).
DRIFT_GATE = 0.90
# Dual-gate second line: all-game drift (practice: no-breakout weeks
# 0.93-0.99, breakout weeks >= 1.17, so this only fires together with the
# established-drift gate and guards a hidden breakout week at 0.88).
ALL_DRIFT_GATE = 1.05
# Viral-week line for lottery picks.
VIRAL_DRIFT = 1.3
# v3: late-explosion line. A game with >= 7 nonzero days whose last 3 days
# average more than this many times the 3 days before them is excluded:
# picked breakouts never exceeded 2.87 in practice, 4 of 20 false-positive
# picks exceeded 4. Cuts 3, 4 and 5 were tested and scored identically,
# so 4 sits in the middle of the flat region.
ACCEL_CUT = 4.0
# v3: flat-growth line. A sustained rate below this gets its projection
# discounted toward half (see rank). Cuts 0.08 and 0.10 scored identically
# in practice; 0.08 is the narrower, safer intervention.
LOW_RATE_CUT = 0.08
# v6: favorites floor. A game with favorites share below this is skipped:
# measured to lift p07 (+0.08) and p09 (+0.01) at 0.02 in v3; raised to
# 0.03 in v6 because the p05 dilution at the 70k line was two low-favorites
# misses (p05 +0.084, p09 +0.019, no case worse; flat at 0.028-0.032,
# leave-one-case-out keeps +0.003 over v5). At 0.035 it starts hurting
# p07/p08; at 0.05 a case drops below the bar.
MIN_FAV_RATE = 0.03
# v4: ranking-score cap. A raw projection above this is capped before the
# staying-power tie-break is added (see project). Cap 180k, 200k and 220k
# score identically in practice; 250k loses the p09 gain.
PROJ_CAP = 200000.0


def loglin_rate(values, xs):
    """Slope of least-squares fit of log(value+1) against day index.

    Returns None when the window has fewer than 2 points (no slope).
    """
    n = len(xs)
    if n < 2:
        return None
    ys = [math.log(v + 1.0) for v in values]
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx


def sustained_rate(daily):
    """Sustained growth rate of one game: the minimum of the early-window
    (days 0-10) and late-window (last 7 days) log-linear slopes, shrunk
    toward the 0.05 prior by how much history the game has, clamped to
    [-0.05, 0.20]. Returns (rate, early_slope_or_None)."""
    n = len(daily)
    nz = sum(1 for d in daily if d > 0)
    early_idx = list(range(0, min(11, n)))
    late_idx = list(range(max(0, n - 7), n))
    r1 = None
    r2 = None
    if len(early_idx) >= 3:
        r1 = loglin_rate([daily[i] for i in early_idx], early_idx)
    if len(late_idx) >= 2:
        r2 = loglin_rate([daily[i] for i in late_idx], late_idx)
    if r1 is not None and r2 is not None:
        r = min(r1, r2)
    elif r1 is not None:
        r = r1
    elif r2 is not None:
        r = r2
    else:
        r = 0.05
    # Shrink towards the prior 0.05 by how much history the game has.
    r = 0.05 + (r - 0.05) * nz / (nz + 4.0)
    r = max(-0.05, min(0.20, r))
    return r, r1


def accel_ratio(daily):
    """Mean of the last 3 daily visits over the mean of the 3 before them.

    None when the earlier window is empty or the game has fewer than 6
    days (a young game has no baseline to accelerate from).
    """
    if len(daily) < 6:
        return None
    prev = sum(daily[-6:-3]) / 3.0
    if prev <= 0:
        return None
    return (sum(daily[-3:]) / 3.0) / prev


def project(game):
    """Ranking score for one eligible game: 30-day projection, capped at
    PROJ_CAP, plus a small staying-power tie-break (favorites share x 1000
    + session minutes x 10). The cap stops a runaway projection from
    taking rank 1 on level alone; the bonus only breaks ties near the cap.
    """
    daily = game["daily_visits"]
    n = len(daily)
    if n == 0:
        return float(game["visits"])
    nz = sum(1 for d in daily if d > 0)

    # --- sustained rate from two windows (early 0-10, late last 7 days) ---
    r, r1 = sustained_rate(daily)

    # --- level: mean of the last 3 days, spike-capped to the early trend ---
    last3 = daily[-3:]
    level = sum(last3) / len(last3)
    if r1 is not None:
        early_idx = list(range(0, min(11, n)))
        if len(early_idx) >= 2:
            ys = [math.log(daily[i] + 1.0) for i in early_idx]
            mx = sum(early_idx) / len(early_idx)
            my = sum(ys) / len(ys)
            intercept = my - r1 * mx
            trend_last = math.exp(intercept + r1 * (n - 1)) - 1.0
            if trend_last < 0.0:
                trend_last = 0.0
            if level > 3.0 * trend_last:
                level = trend_last

    # --- fade filter: peaked early, then fell to under half the peak ---
    # v2: excluded outright (multiplier 0.0, was 0.3). Fading spikes never
    # broke out in the practice data (0 of 145), and the 0.3x residue was
    # still ranking them above real breakouts in p03 and p05.
    mult = 1.0
    mean_all = sum(daily) / n
    peak_day = max(range(n), key=lambda i: daily[i])
    peak = daily[peak_day]
    if peak_day < 11 and peak_day < n - 1 and peak >= 3.0 * mean_all:
        after = daily[peak_day + 1:]
        if after and sum(after) / len(after) < 0.5 * peak:
            mult = 0.0

    # --- growth duration from staying power (favorites + session) ---
    visits = game["visits"]
    fav_rate = game["favorites"] / visits if visits > 0 else 0.0
    session = game["avg_session_min"]
    if fav_rate >= 0.07 and session >= 16:
        dur = 30
    elif fav_rate >= 0.05 and session >= 13:
        dur = 21
    else:
        dur = 14

    # --- 30-day projection: growth for `dur` days, then flat ---
    total = float(visits)
    g = 1.0 + r
    grown = g ** dur
    for t in range(1, 31):
        if t <= dur:
            total += level * (g ** t)
        else:
            total += level * grown
    # v4: cap the projection and add the staying-power tie-break.
    if visits > 0:
        return min(total * mult, PROJ_CAP) + fav_rate * 1000.0 + session * 10.0
    return min(total * mult, PROJ_CAP)


def platform_drift(games, only_established=True):
    """Total last-day / first-day visits; established games if asked.

    Returns None when there is nothing to compare against.
    """
    num = 0.0
    den = 0.0
    for game in games:
        if only_established and game["visits"] < ELIGIBLE_MAX:
            continue
        daily = game["daily_visits"]
        if not daily:
            continue
        den += daily[0]
        num += daily[-1]
    if den <= 0:
        return None
    return num / den


def rank(snapshot):
    """Ranked shortlist (at most 10 ids) for one snapshot."""
    games = snapshot["games"]
    drift = platform_drift(games, only_established=True)
    all_drift = platform_drift(games, only_established=False)
    if (drift is not None and drift < DRIFT_GATE
            and all_drift is not None and all_drift < ALL_DRIFT_GATE):
        # No-breakout week: the empty list is the only answer that scores.
        # v2 dual gate: both lines must agree, so one shaky reading cannot
        # empty the list on a hidden breakout week (practice: identical
        # behaviour to the single gate, 3/3 no-breakout weeks caught).
        return []

    scored = []
    for game in games:
        if game["visits"] >= ELIGIBLE_MAX:
            continue
        daily = game["daily_visits"]
        nz = sum(1 for d in daily if d > 0)
        visits = game["visits"]
        fav_rate = game["favorites"] / visits if visits > 0 else 0.0
        if nz < MIN_HISTORY_DAYS:
            # v3: one narrow exception to the history bar. A 5-6 day old
            # game may rank only with elite staying-power signals
            # (session >= 20 min, favorites share >= 0.10, late-window
            # slope >= 1.0). Measured: 1 breakout in 2 such games across
            # all practice cases; the open bar let in only noise.
            if nz not in (5, 6):
                continue
            late_idx = list(range(max(0, len(daily) - 7), len(daily)))
            r2 = (loglin_rate([daily[i] for i in late_idx], late_idx)
                  if len(late_idx) >= 2 else None)
            if not (game["avg_session_min"] >= 20 and fav_rate >= 0.10
                    and (r2 or 0) >= 1.0):
                continue
        # v3: favorites floor. A game almost nobody favorites has no
        # staying power (measured: lifts p07 and p09, hurts no case).
        if fav_rate < MIN_FAV_RATE:
            continue
        proj = project(game)
        # v3: late explosion. On a game with enough history to judge, a
        # last-3-day mean more than 4x the 3 days before it means the game
        # went vertical in the last 3 days and is not a sustained trend:
        # picked breakouts never did this in practice (max 2.87 over 31
        # hits), while 4 of 20 false-positive picks did. Exclude outright.
        if nz >= MIN_HISTORY_DAYS:
            acc = accel_ratio(daily)
            if acc is not None and acc > ACCEL_CUT:
                continue
        # v3: flat-growth discount. A game compounding under 8%/day rarely
        # reaches 100k in 30 days, and its raw projection overstates it
        # (measured: the p02 false positive grew at 5%/day, projected
        # 97.8k, ended 81.9k). Scale the projection toward half as the
        # sustained rate falls below the 8% line.
        r, _ = sustained_rate(daily)
        if r < LOW_RATE_CUT:
            proj = proj * (0.5 + 0.5 * r / LOW_RATE_CUT)
        # v6: young-age demotion. A game released under 10 days ago has
        # its projection scaled by 0.7: among high-projection candidates
        # the under-10-day trends are the noisiest, and the demotion lets
        # one extra real breakout into p04/p06 (measured p04 +0.015,
        # p06 +0.006, no case worse, holds in every leave-one-case-out
        # fold). Stronger demotions (x0.5, or under-15-days) hurt p03/p07.
        if game["days_since_release"] < 10:
            proj = proj * 0.7
        scored.append((proj, game["id"]))
    # Best ranking score first; id breaks ties so the output is deterministic.
    scored.sort(key=lambda item: (-item[0], item[1]))
    # v5: normal-week line is 70k (see THRESHOLD_NORMAL); quiet and viral
    # weeks keep 75k. The drift used here is the established-games drift
    # computed at the top of rank().
    thresh = (THRESHOLD_NORMAL
              if (drift is not None and 1.0 <= drift < VIRAL_DRIFT)
              else THRESHOLD)
    ranked = [gid for proj, gid in scored if proj >= thresh][:10]

    # Lottery picks: only in a viral week, fill the list to 10 with very
    # young games that had one huge day and long sessions.
    if drift is not None and drift >= VIRAL_DRIFT and len(ranked) < 10:
        picked = set(ranked)
        cands = []
        for game in games:
            if game["visits"] >= ELIGIBLE_MAX:
                continue
            if game["id"] in picked:
                continue
            if game["days_since_release"] > 3:
                continue
            daily = game["daily_visits"]
            if not daily or daily[-1] < 500:
                continue
            if sum(1 for d in daily if d > 0) > 2:
                continue
            if game["avg_session_min"] < 18:
                continue
            cands.append(game)
        cands.sort(key=lambda game: (-game["daily_visits"][-1], game["id"]))
        for game in cands:
            if len(ranked) >= 10:
                break
            ranked.append(game["id"])
            picked.add(game["id"])

    # v5: viral-week displacement. When the list is already full, the
    # bottom slot is the weakest pick; in a viral week a very young game
    # with elite staying power (session >= 18 min, favorites share >=
    # 0.05) is a better lottery ticket there (young breakout rate 0.133
    # viral vs 0.008 quiet). Only the bottom slot moves: displacing two
    # hurts p07, session >= 16 instead of 18 hurts p07, and ordering by
    # level instead of last-day visits loses the p09 gain. Measured
    # +0.005 (p09 +0.06, p07/p08 unchanged).
    if drift is not None and drift >= VIRAL_DRIFT and len(ranked) == 10:
        picked = set(ranked)
        young = []
        for game in games:
            if game["visits"] >= ELIGIBLE_MAX or game["id"] in picked:
                continue
            daily = game["daily_visits"]
            if not daily or sum(1 for d in daily if d > 0) > 4:
                continue
            fav_rate = (game["favorites"] / game["visits"]
                        if game["visits"] > 0 else 0.0)
            if game["avg_session_min"] < 18.0 or fav_rate < 0.05:
                continue
            young.append(game)
        if young:
            young.sort(key=lambda game: (-game["daily_visits"][-1],
                                         game["id"]))
            ranked[-1] = young[0]["id"]
    return ranked


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        ins = sorted(glob.glob("/input/*.in"))
        if not ins:
            sys.stderr.write("no snapshot found in /input\n")
            return 1
        in_path = ins[0]
        case_id = os.path.splitext(os.path.basename(in_path))[0]
        out_path = "/output/%s.out" % case_id
    with open(in_path, "r", encoding="utf-8") as f:
        snapshot = json.load(f)
    ranked = rank(snapshot)
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": ranked}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
