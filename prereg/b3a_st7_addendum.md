# Batch 3 addendum A: ST-7 on 100 new seeds (paper 7). PRE-REGISTRATION (written from 21:19 PIT clock; freeze time =
the git commit that adds designs/b3a_st7_addendum.sha256)

Chosen under the lead's standing OK (12-02 evening). Pre-registered after batch 3, paper 7's review 1 and its ST-7
seed-sensitivity analysis were known.

## Why
ST-7 (b3_stakeholder.md): ret(PC) − ret(RC) > 0 with CI lower bound > 0: "persistence adds sharing beyond the link".
On 30 seeds: +0.045, CI lower bound +0.00007 with the frozen bootstrap seed. It is above 0 for only 49% of 200 other
bootstrap seeds, so paper 7 reports it as indeterminate. More seeds resolve it.

## Design
Arms PC (persistent partners, link cut: NODEATH, INV_FREE) and RC (random re-pairing each round, link cut), exactly
as frozen in batch 3 (e3c_sim.py, hash in b3_stakeholder.sha256, verified OK; `--gens 300`). 100 new tags
_b3a00.._b3a99, 10 per job, 20 jobs, paired. Host: PIT (amd-3) via pit_run.sh. e3c_sim gave byte-identical outputs
on intel-1 (the batch 3 host) and amd-3 (24/24 files, paper 7 §6).

## Prediction (frozen; scorer b3a_score.py, same readout as b3_score.py)
A-ST-7: d = ret(PC) − ret(RC) per tag, bootstrap B 10000, seed 12345.
| Outcome | Rule | Prior |
|---|---|---|
| RESOLVED POSITIVE | mean > 0 and CI lower bound > 0 | 0.45 |
| RESOLVED NEGATIVE | CI upper bound < 0.02 | 0.2 |
| UNRESOLVED | otherwise | 0.35 |
The frozen ST-7 verdict (HIT by the frozen scorer, reported as indeterminate) is unchanged by anything here.

## Undefined / missing
Registered undefined state: no shared hunt in the window (as b3_score.py), excluded and listed. Anything else
missing stops the scorer. No pilot (frozen batch 3 arms and code).
