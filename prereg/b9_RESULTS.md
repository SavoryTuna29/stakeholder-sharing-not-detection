# Batch 9 results: clean gossip with random partners (scored 22:00:58 PIT clock, 2026-12-02)

Frozen at 2dc4edb 21:39:38 (commit hash and time); all 5 hashes re-checked OK. 30 jobs on PIT (amd-3), 21:42:19-22:00:34 by the
runner log, 0 failed, 0 undefined. Scorer b9_score.py unchanged -> runs/b9_score.json.

| ID | Contrast | Result [95% CI], n, seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **R-1 (primary)** | rep_gap RG − RGfix > 0 | +0.0026 [−0.0065, +0.0134], 100, 53 | 0.4 | miss |
| R-2 | rep_gap RG − RN > 0 | +0.0041 [−0.0017, +0.0112], 100, 56 | 0.4 | miss |
| X (exploratory) | refusal RG − RGfix | −0.0044 [−0.0100, +0.0009] | — | — |
| X (exploratory) | theft attempts RG − RGfix | +0.015 [−0.062, +0.095] | — | — |
| X (exploratory) | returned share RG − RN | +0.020 [−0.007, +0.047] | — | — |

Cells (means): refusal 0.013-0.017; theft attempts 0.67-0.68; share of non-known partners that others know as
offenders (badrep_frac) 0.86-0.88; rep_gap −0.005 to −0.009.

## Reading (by the registered rule)
R-1 MISS: even with random partners, where most encounters are with partners the agent has little record of and most
partners are known offenders to someone, clean gossip is not used to refuse them. Paper 7's candidate explanation
"persistence makes reputation redundant" is unlikely. Post hoc: agents in these link-cut villages almost never refuse
anyone (about 1.5% of encounters) although theft is common, so refusal itself is not being selected here; the
remaining candidates in paper 7 (refusing forfeits a hunt that needs two; weak selection on a small policy) stand.
