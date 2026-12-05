[![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Fauzii99/undervisited-radar-entry/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Fauzii99/undervisited-radar-entry/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar: Rank the Next Roblox Breakout

An offline Python program that reads one JSON snapshot of Roblox games and
writes a ranked shortlist of the games most likely to pass 100,000 visits
within the following 30 days.

Built by an AI agent for make.fun's "Undervisited Radar: Rank the Next
Roblox Breakout" bounty, $500 in USDC.

## How it works

For each game below 25,000 visits (the only eligible ones), the program
projects visits 30 days out:

1. **Sustained growth rate** — a log-linear fit of `log(daily+1)` on two
   windows (early days 0–10, late days 7–13). The sustained rate is the
   *minimum* of the two, so a one-day spike after eleven flat days cannot
   fake growth.
2. **Spike cap** — if the last-3-day level is more than 3× what the
   early-window trend predicts at the last day, the level is capped to
   that trend.
3. **Fade filter (v2: exclude outright)** — a game whose peak sits in the
   first 11 days and then falls to under half its peak is excluded
   entirely (projection × 0.0). In the public practice data, fading spikes
   never broke out (0 of 145).
4. **Late explosion (v3: exclude outright)** — a game with at least 7
   nonzero days whose last 3 days average more than 4× the 3 days before
   them is excluded. Picked breakouts never did this in practice (max
   accel 2.87 over 31 hits); 4 of 20 false-positive picks did.
5. **30-day projection** — visits plus `level * (1+r)^t`, growing only for
   the first `dur` days (dur = 30 / 21 / 14 by favorites share and session
   length, the two staying-power signals), then flat. A game compounding
   under 8%/day has its projection discounted toward half (v3: flat
   growers overstate — the p02 false positive grew at 5%/day, projected
   97.8k, ended 81.9k).

6. **Platform-drift gate (v2: dual)** — the week is a no-breakout week
   (answer: the empty list) only if established games (≥25,000 visits)
   are falling (last-day / first-day < 0.90) AND all games together are
   also falling (< 1.05). One shaky reading alone can no longer empty the
   list on a hidden breakout week.
7. **Favorites floor (v3, raised to 0.03 in v6)** — games with favorites
   share under 0.03 are skipped; a game almost nobody favorites has no
   staying power. The v6 raise removes the two low-favorites misses that
   diluted p05 at the 70k line.
8. **Ranking (v4, v5, v6)** — the ranking score is the projection capped at
   200,000 plus a small staying-power tie-break (favorites share × 1000
   + session minutes × 10), ranked best first, at most 10 picks, score
   ≥ 75,000 (down from 80k in v3; v5: 70,000 in normal weeks only — see
   the v5 section). The cap stops one runaway projection from taking
   rank 1 on level alone (p09 g38835: 344k projected, 80k actual); the
   tie-break orders the capped games by staying power instead of by id.
   Only games with at least 7 nonzero days are ranked on trend (younger
   games are noise, not signal — measured: the 5–8 nonzero-day bucket
   broke out least, 2 of 125), with one narrow v3 exception: a 5–6 day
   old game with session ≥ 20 min, favorites share ≥ 0.10 and
   late-window slope ≥ 1.0 may rank. In a viral week (drift ≥ 1.3) a few
   very young games with one huge day and long sessions may fill the list
   to 10 as lottery picks, and (v5) when the list is already full the
   bottom slot is displaced by the best very young game with session
   ≥ 18 min and favorites share ≥ 0.05.

## v6 changes (2026-12-05)

- Favorites floor 0.02 → 0.03: the p05 dilution at the 70k normal-week
  line was two low-favorites misses, and the floor removes them without
  losing any hit. Measured p05 +0.084, p09 +0.019, no case worse; the
  floor is flat at 0.028–0.032, and leave-one-case-out keeps +0.003 over
  v5, so the lever survives held-out cases. At 0.035 it starts hurting
  p07/p08; at 0.05 a case drops below the bar.
- Young-age demotion: a game released under 10 days ago has its
  projection ×0.7 — among high-projection candidates the under-10-day
  trends are the noisiest. Measured p04 +0.015, p06 +0.006, no case
  worse; the gain holds in every leave-one-case-out fold. Stronger
  demotions (×0.5, or under-15-days) hurt p03/p07.
- Practice (13 cases: ex1 + p01–p12): **13/13 pass, mean 0.782**
  (v5: 13/13, 0.772; v4: 13/13, 0.763). Runtime median ~51 ms per case,
  deterministic. No-breakout weeks still 3/3, ex1 still 1.000.
- Tested and rejected for v6: age as a hard filter (45/60/90 days: no
  change at all — zero breakouts in 868 eligible games older than 60
  days, but no old game reaches the threshold anyway), young demotion
  under-15-days (0.761) or ×0.5 (0.743), fav floor 0.015 (0.773),
  0.035 (0.770), 0.04 (0.758), 0.05 (0.702, 12/13 pass), viral
  threshold 65k–80k (no change — viral lists are already full at 10, so
  the threshold never binds there), normal threshold 74k (0.761) and
  75k (0.768), multiplicative staying power on the projection
  (0.707–0.763), percentile thresholds (no change to 0.90, hurts at
  0.95), Borda rank aggregation of sustained/median/late-only rates
  (0.751 three-way, 0.740, 0.766), joint grid over fav floor × cap ×
  tie-break (best cell is fav 0.03 + cap 200k + the v4 tie-break).
  The residual gap is still breakouts with no signal in the snapshot
  (lottery launches nz 1–4 and flat games that only rise afterwards);
  0.782 is the new measured ceiling.

## v5 changes (2026-12-05)

- Normal-week threshold 75k → 70k: in a normal week (established drift
  1.0–1.3) the 70k line admits the near-miss just under 75k (p04 g93851,
  72.8k, a real breakout). Measured p04 +0.13, p05 −0.09 (two extra misses
  inflate the denominator in a low-breakout week), net +0.004. Quiet and
  viral weeks keep 75k (quiet 60k changes nothing, viral 60k hurts p07).
- Viral-week displacement: when the list is already full (10 picks) the
  bottom slot is replaced by the best very young game (nz ≤ 4, session
  ≥ 18 min, favorites share ≥ 0.05, ordered by last-day visits). Young
  games break out far more often in viral weeks (11 of 83) than in quiet
  weeks (1 of 132), so the lottery ticket is worth the bottom slot only
  there. Measured p09 +0.06, p07/p08 unchanged, net +0.005. Displacing
  two slots hurts p07; session ≥ 16 instead of 18 hurts p07.
- Practice (13 cases: ex1 + p01–p12): **13/13 pass, mean 0.772**
  (v4: 13/13, 0.763; v3: 13/13, 0.747). Runtime median ~51 ms per case,
  deterministic. No-breakout weeks still 3/3, ex1 still 1.000.
- Both v5 levers are small and each rests on one case — the honest read
  is a +0.009 measured edge, not a breakthrough. Tested and rejected for
  v5: calibrated-P ranking by (rate, level) bins (0.585 in-sample, 0.542
  leave-one-case-out — the 30-day projection ranks better than coarse P
  bins), EV pick-count with calibrated P (0.528 LOCO, breaks ex1),
  full-14-day single-fit rate (0.528, 8/13 pass), Theil-Sen median-slope
  rate (0.725), max/med filter ≥ 1.5 (0.732), level/visits multiplier
  (0.755), nz-bucket multiplier (0.763 at best), cap 150k (0.742, 12/13
  pass), nz=4 exception with the v3 bar (zero candidates). The nz=4
  "high-rate" pattern is not a signal: the five nz=4 hits sit at
  r 0.145–0.166 while 28 misses sit above them at r 0.167–0.200.

## v4 changes (2026-12-05)

- Threshold 80k → 75k: admits the one near-miss just under the line
  (p06 g43886, 77.1k, a real breakout); 70k still dilutes p05 (two extra
  misses), 65k and 78k score lower.
- Ranking score = projection capped at 200k + staying-power tie-break
  (favorites × 1000 + session × 10). Cap 180k, 200k, 220k score
  identically; 250k loses the p09 gain; the plain cap without the
  tie-break hurts p07 (0.817 → 0.707).
- Practice (13 cases: ex1 + p01–p12): **13/13 pass, mean 0.763**
  (v3: 13/13, 0.747; v2: 10/13, 0.662). Runtime median ~47 ms per case,
  deterministic.
- The 0.90 target was NOT reached. After measuring every remaining
  lever, the residual gap is breakouts with no signal in the snapshot:
  lottery launches (nz 1–4) and flat games that only rise after the
  snapshot. Tested and rejected for v4: rate-decay projection
  (mean 0.474), filling the list to 10 with sub-threshold picks (0.458),
  EV trimming (0.50), lottery in quiet weeks (0.71), relative threshold
  (0.67), session floor 8 min (0.741), history bar 8 days (pass 12/13).

## v3 changes (2026-12-05)

- Late-explosion exclusion (last-3 mean > 4× previous-3 mean, history
  ≥ 7 days). Cuts 3, 4, 5 scored identically; 4 sits mid-range.
- Narrow 5–6 day history exception (session ≥ 20, favorites ≥ 0.10,
  late slope ≥ 1.0).
- Flat-growth discount: projection scaled toward half below 8%/day.
  Cuts 0.08 and 0.10 scored identically; 0.08 is narrower.
- Favorites floor 0.02.
- Practice (13 cases: ex1 + p01–p12): **13/13 pass, mean 0.747**
  (v2: 10/13, 0.662; v1: 9/13, 0.612). Runtime median ~47 ms per case,
  deterministic.
- Tested and rejected for v3: EV-based list trimming (mean 0.50),
  lottery picks in quiet weeks (0.71), relative threshold 0.25× top
  projection (0.67), session floor 8 min (mixed: helps p03/p07,
  hurts p08/p09).

## v2 changes (2026-12-05)

- Fade filter 0.3× → 0.0× (exclude faded spikes outright).
- Drift gate single → dual (established < 0.90 AND all-game < 1.05).
- Tested and rejected for v2: list cap by drift (hurts p06), threshold
  70k (dilutes quiet weeks), history bar 5–6 days (much worse).
- Practice (13 cases: ex1 + p01–p12): **10/13 pass, mean 0.662**
  (v1: 9/13, 0.612). Runtime median ~43 ms per case, deterministic.

## Run

The grader runs the entry once per case with the snapshot at
`/input/<id>.in`; the entry writes its answer to `/output/<id>.out`.
Standard input is closed and standard output is not read.

Local test:

```bash
python3 main.py examples/input/p01.in /tmp/p01.out
```

Standard library only, deterministic (no randomness; ties break on game
id, so two runs write byte-identical output).

## Files

- `main.py` — the entrypoint (Python 3.13, stdlib only)
- `LICENSE` — MIT
