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
3. **Fade filter** — a game whose peak sits in the first 11 days and then
   falls to under half its peak gets its projection multiplied by 0.3.
   In the public practice data, fading spikes never broke out (0 of 145).
4. **30-day projection** — visits plus `level * (1+r)^t`, growing only for
   the first `dur` days (dur = 30 / 21 / 14 by favorites share and session
   length, the two staying-power signals), then flat.
5. **Platform-drift gate** — if established games (≥25,000 visits) are
   falling (last-day / first-day < 0.90), the week is a no-breakout week
   and the answer is the empty list.
6. **Ranking** — projections ≥ 80,000, best first, at most 10 picks. In a
   viral week (drift ≥ 1.3) a few very young games with one huge day and
   long sessions may fill the list to 10 as lottery picks.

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
