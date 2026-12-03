# Batch 17r: exploratory replicate of batch 17 on fresh seeds (note written 2026-12-03 04:00:51, before running)
- **Purpose:** nucbox is free, so batch 17's design is repeated with frozen e4m_sim.py, the same arms and args, and
  30 NEW seeds (_b17r00.._b17r29).
- **Host:** nucbox (amd class). Correction (version 2 review): e4m was not byte-checked on nucbox; that is acceptable
  for an exploratory replicate on new seeds.
- **Readouts:** scored with b17_score_d1.py's definitions on the new tags. Exploratory: a robustness check for paper
  7 v2, not a new confirmatory test.
- **Expectation:** the same signs as batch 17 (P-1, P-2, P-4, P-5 positive; P-3 about 0).

## Result (scored 2026-12-03 04:35:36 PIT clock; b17r_score.py = b17_score_d1.py with tags _b17r)
- **Manipulation check:** PASSED (designs/mancheck_b17r.json, strict). 210 of 210 runs on nucbox.
- **Every sign replicates batch 17:**
  - P − Pcost +0.138 [+0.079, +0.197];
  - P − Pcap +0.083 [+0.014, +0.156];
  - interaction −0.015 [−0.073, +0.045];
  - Pns − PIns +0.130 [+0.087, +0.170];
  - P − PI +0.114 [+0.062, +0.171];
  - P − PN −0.064 [−0.146, +0.008].
- Same verdict pattern as batch 17. Both stakeholder channels (energy cost and energy cap of investment) lower
  sharing, and theft does not mediate it, on 60 seeds in all.
