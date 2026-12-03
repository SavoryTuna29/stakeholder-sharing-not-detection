# E3b calibration plan (declared 12-02 before the grid ran; throwaway seeds _cal_b2s1.._cal_b2s3 only)

**Try 0 (12-02, 5 pm).** Settings: PERSIST = 1, no exogenous break, E3 cal4 constants. Results on the 3 cal seeds:
- Cooperation bootstraps:
  - alive_end is 0.74–0.79 (vs 0.00–0.07 with PERSIST = 0 on the same seeds);
  - fair share (ret) is 0.25–0.28 (vs 0.04–0.06).
- No adversity remains:
  - steal_att is 0.03–0.11 and refuse is about 0.01;
  - detect_gap_fam is about 0.
- Evolved agents are naive in the frozen test: exploit is 0.60–0.70 (random genomes 0.25).
- World B with PERSIST collapses to send 0 in 3/3 seeds.
- Verdict: FAIL (steal in range 1/3; detection 0/3).

**Grid (world A, PERSIST = 1, 300 generations, 3 cal seeds).** Agents must meet strangers for reputation and
detection to matter, so the grid adds exogenous partner turnover (BREAK_P) and makes theft more tempting:

| id | BREAK_P | STEAL_MAX | FINE | P_DET0 |
|---|---|---|---|---|
| c1 | 0.2 | 0.5 | 1.0 | 0.3 |
| c2 | 0.5 | 0.5 | 1.0 | 0.3 |
| c3 | 0.2 | 1.0 | 0.5 | 0.3 |
| c4 | 0.5 | 1.0 | 0.5 | 0.3 |
| c5 | 0.2 | 1.0 | 0.5 | 0.1 |
| c6 | 0.5 | 1.0 | 0.5 | 0.1 |

**Pass criterion:** all of the following, in at least 2 of the 3 cal seeds, over generations 200–299:
- steal_att mean in [0.1, 0.7];
- detect_gap_fam mean > 0.02 (refusal of known offenders minus refusal of familiar non-offenders, which removes
  the E3 familiarity confound);
- alive_end mean >= 0.3.

**Selection rule:** the first passing setting in the order c1, c2, c3, c4, c5, c6 (least change first). If none
passes, E3b is reported as a calibration failure and its main grid runs as EXPLORATORY only (no confirmatory
predictions).

World B gets the same BREAK_P as the chosen A setting. All settings and results are reported.

## Grid results (12-02, 6 pm; runs/b2pilot/cal_c1..c6)
Every setting passes in 0 of 3 seeds, so the verdict is **FAIL**. The main grid is EXPLORATORY; see b2_batch2.md section 4.
- Theft lands in range only alongside collapse (refuse ≥ 0.9, everyone dead) or near-universal theft (≥ 0.95).
- detect_gap_fam is ≤ 0.031 in all 17 seed-runs that have a value and negative in 14. The 18th (c2 s2) collapsed
  with no known offender left to measure.
- The best detect_gap_fam, c5 s2 at +0.031, came with alive_end 0.15.
