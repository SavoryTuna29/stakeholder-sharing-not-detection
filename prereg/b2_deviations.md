# Batch 2: deviations from the frozen prereg (b2_batch2.md, frozen ddd80a8)
The frozen files are not edited. Hashes were re-verified after the runs: 8/8 OK.

## D1 (12-02, 4:25 pm): the readout guard stopped E3b on two collapsed villages
**What happened.** b2_score.py requires detect_gap_fam (dgf) in every A-family run. In two runs every agent was
dead through the whole late window, so there were no encounters and dgf is undefined:
- e3b A _b2t02;
- e3b5 Ashuf _b2t07.
The guard (added after b1 D1) cannot tell "undefined because the village collapsed" from "missing column", so it
stopped the scorer before any E3b result was printed.

**Fix.** `b2_score_d1.py` runs the frozen scorer unchanged except for one guard rule:
- a run with dgf NaN AND alive_end 0 is excluded from the dgf readout only, and listed in
  runs/b2_score_d1_excluded.json;
- any other missing dgf still stops the scorer.
Every other readout and prediction is computed exactly as frozen.
- Effect: E3-7 uses n = 29 instead of 30 in the e3b A cell. Ashuf's dgf is not used by any prediction.
- E1b is unaffected: same numbers from the frozen scorer alone.

**Lesson for the guard.** Extinct or collapsed runs need an explicit "undefined" state, separate from "missing".
