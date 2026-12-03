# Batch 3 results: stakeholder hypothesis (12-02, 5:10 pm). Frozen 68f8893; hashes re-verified 5/5; 180 runs on msi, 0 failed
Scored by the frozen b3_score.py (runs/b3_score.json). Registered undefined state used: ret is undefined in 3 PN runs
(PN_b3s00, _b3s11, _b3s23). Those villages collapsed into universal refusal, with no shared hunt in the window.

| ID | Prediction | P | Result | Verdict |
|---|---|---|---|---|
| **ST-1 (primary)** | ret P − PC > 0 | 0.8 | +0.097 [0.047, 0.144], 24/30 | **HIT** |
| ST-2 | ret P − PN, CI upper < 0.05 | 0.55 | −0.087 [−0.152, −0.024] (PN shares MORE) | HIT |
| ST-3 | ret P − PI > 0 | 0.65 | +0.116 [0.075, 0.158], 26/30 | HIT |
| ST-4 (lead) | dgf in PC > 0.02 | 0.1 | −0.015 [−0.026, −0.006] | miss |
| ST-5 | disc PC − P > 0 | 0.15 | +0.007 [−0.042, 0.050] | miss |
| ST-6 | ret PC − PCshuf > 0 | 0.3 | +0.028 [−0.009, 0.067] | miss |
| ST-7 | ret PC − RC > 0 | 0.35 | +0.045, CI lower bound about +0.000 | HIT (borderline) |

Cell means (late window):

| | P | PC | PN | PI | RC | PCshuf |
|---|---|---|---|---|---|---|
| ret | 0.21 | 0.11 | 0.28 | 0.10 | 0.07 | 0.09 |
| steal | 0.13 | 0.67 | 0.23 | 0.64 | 0.68 | 0.79 |
| refuse | 0.15 | 0.01 | 0.43 | 0.01 | 0.02 | 0.01 |
| alive | 0.49 | 1.0 | 1.0 | 0.97 | 1.0 | 1.0 |

**Reading, as registered:** ST-1 HIT with ST-4 MISS. The stakeholder link carries sharing, and cutting it does not make
detection evolve. The link that matters is energy → hunting investment (ST-3); death is not it (ST-2). The detect
gap is negative in every arm, and discrimination in the zoo test is about 0 everywhere.

**Not predicted:**
- Removing death alone RAISES sharing (+0.087) and refusal (0.43). Mechanism hypothesis only: without death a
  cheated partner stays in the pool, so refusing it carries no cost of losing the partner.
- Free investment raises theft from 0.13 to about 0.65.

**Caveats:**
- ST-7 sits on its threshold. This experiment ran on one CPU class only (msi). By the paper-6 lesson, a cross-class
  check is needed before ST-7 is quoted.
- Exploratory origin: the hypothesis came from batch 2's exploratory E3b. This batch is its first confirmatory test.
