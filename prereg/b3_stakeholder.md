# Batch 3: the stakeholder hypothesis (E3 follow-up). PRE-REGISTRATION (dated 2026-12-02, evening)
Lead 12-02: "design + freeze + run the E3 'stakeholder' confirmatory follow-up (persistence makes sharing pay via
partner survival: e.g. arms that cut the survival link ... and predict detection then evolves). Exploratory→
confirmatory rules apply."
Parent: batch 2 E3b (EXPLORATORY; designs/b2_batch2.md, b2_RESULTS.md). The hypothesis came from that exploratory
result. This batch tests it on fresh seeds with predictions written before any of its runs.

Code: e3c_sim.py = e3b_sim.py (frozen in batch 2) + two switches, off by default:
- NODEATH: nobody dies; energy may go negative; fitness = 1 + e / E0.
- INV_FREE: hunt investment is effort, not energy (x = SEND · INV_MAX, nothing deducted), so a starving or cheated
  partner hunts exactly as well as a well-fed one.
Both off is byte-identical to e3b_sim (unit test, and a pilot rerun of PERSIST on the cal seeds is byte-identical to
batch 2's calA_p1 on msi: log.csv and test_summary.csv). Tests: test_e3c.py 17/17.
Scorer: b3_score.py (readout_guard v2). Queue: b3_queue.py. Hashes: designs/b3_stakeholder.sha256.

## 1. Hypothesis
In persistent partnerships, fair sharing of the kill pays the carrier because its partner's condition feeds back into
the carrier's own future hunts (the stakeholder effect; Roberts 2005), not because partners detect and leave
cheaters. Cutting that feedback should remove sharing. The lead's further prediction is that detection then evolves,
because leaving becomes the only enforcement.

## 2. Arms (world A only, 300 generations, 30 paired tags _b3s00.._b3s29, msi only)
| arm | partnerships | death | hunt investment | records |
|---|---|---|---|---|
| P | persistent | yes | from energy | own |
| PC | persistent | **no** | **free** | own |
| PN | persistent | **no** | from energy | own |
| PI | persistent | yes | **free** | own |
| RC | random each round | no | free | own |
| PCshuf | persistent | no | free | **shuffled** (E3 control) |

## 3. Pilot (throwaway seeds _cal_b2s1..3, 300 generations; runs/b2pilot/b3p_*; excluded from every result)
| arm | fair share (ret), 3 seeds | refuse | detect_gap_fam |
|---|---|---|---|
| P | 0.27, 0.25, 0.28 | ≈ 0.01 | ≈ 0 |
| PC | 0.17, 0.05, 0.03 | ≈ 0 | −0.10 to 0 |
| PN | 0.31, 0.33, 0.29 | 0.01–0.98 | ≤ 0 |
| PI | 0.04, 0.24, 0.20 | ≈ 0 | ≤ 0 |
| RC | 0.21, 0.06, 0.05 | ≈ 0 | ≈ 0 |
| PCshuf | 0.02, 0.16, 0.04 | ≈ 0 | ≈ 0 |

Pilot reading: the link that matters looks like energy → investment (PI), not death (PN). Detection never evolves.
In one PN seed the village collapsed into universal refusal.

## 4. Readouts and predictions
Per tag, over generations 200–299:
- ret: the carrier's returned share of the kill;
- dgf: detect_gap_fam;
- disc: the frozen zoo test, send to the honest cooperator minus mean send to {fake, always-defect}.

Paired bootstrap 95% CI. Probabilities were set after the 3-seed pilot.

| ID | Prediction | Probability |
|---|---|---|
| **ST-1 (primary)** | ret P − PC > 0, CI lower bound > 0. Cutting the stakeholder link removes sharing. | 0.8 |
| ST-2 | ret P − PN, CI upper bound < 0.05. Removing death alone does not remove sharing. | 0.55 |
| ST-3 | ret P − PI > 0, CI lower bound > 0. Removing the energy → investment link alone does. | 0.65 |
| ST-4 (the lead's prediction) | dgf in PC > 0.02, CI lower bound > 0. Detection evolves once the link is cut. | 0.1 |
| ST-5 | disc PC − P > 0, CI lower bound > 0 | 0.15 |
| ST-6 | ret PC − PCshuf > 0, CI lower bound > 0. Residual sharing in PC uses partner-specific records. | 0.3 |
| ST-7 | ret PC − RC > 0, CI lower bound > 0. Persistence adds sharing beyond the link. | 0.35 |

**Readings registered now.**
- ST-1 HIT with ST-4 MISS: the stakeholder effect carries sharing, and cutting it does not make detection evolve.
  The E3/E3b design lacks a path to conditional refusal.
- ST-1 HIT with ST-4 HIT: the lead's account holds; enforcement switches to detection.
- ST-1 MISS: the stakeholder hypothesis fails.

**Registered undefined state:** ret and dgf are undefined in a run with no accepted, shared hunt in the whole
window (all rows NaN). Such runs are excluded from that readout only and listed. Anything else missing stops the
scorer.

## 5. Gates
- Unit tests 17/17.
- Determinism and identity: the pilot P arm is byte-identical to the batch 2 run on the same seeds (msi).
- Scorer: all 18 jobs ran as a 6-generation smoke on the real tags and were scored with no missing readout. The
  outputs were deleted (disclosed).
- remote_pool.py was edited after batch 2's hash (scheduler only, to add e3c_sim). Batch 2 results were already
  fetched and verified, and no b2 number depends on the pool.
- Related work (G25): stakeholder theory (Roberts 2005, Animal Behaviour); walk-away / partner choice (Aktipis 2004);
  biological markets (Noë & Hammerstein 1994). Our test separates two channels for a "partner's future value"
  (survival vs investment capacity) in an evolved agent model. Novelty: modest.
