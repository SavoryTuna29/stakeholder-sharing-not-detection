# Batch 2: bandwidth-limited cultural ratchet (E1b) and natural adversity → unseen trust game (E3b). PRE-REGISTRATION
Lead instruction 12-02: "Proceed with batch 2 design (social/trust world + bandwidth-limited ratchet), same gates."
Parent: Projects/ALife-Research/GI_EXPERIMENTS.md E1 and E3.
- E1b is the "real test" the E1 red team asked for (fleet/c2/out/20261130-115916_alife_e1_redteam.md; designs/expE1_results.md).
- E3b is the E3 build (fleet/c2/work/e3_build, account 2) plus a fix for its calibration failure.

Code: e1b_ratchet.py, e3b_sim.py (numpy, 1 thread). Tests: test_e1b.py 6/6, test_e3b.py 15/15. Scorer: b2_score.py
(every readout through score_guard.require; b1 deviation D1). Queues: b2_queue.py. Frozen with their hashes in
designs/b2_batch2.sha256.

## 1. Status in one paragraph
- **E1b is confirmatory.**
- **E3b is EXPLORATORY.** Its calibration failed under the rule declared before the grid ran
  (designs/b2_e3b_calibration.md, section 4 here). Its predictions are scored and reported, but never as
  confirmatory results.

## 2. E1b: bandwidth-limited cultural ratchet, rebuilt
**Model.** Same as E1 (M = 64 items, F = 16 features, N = 100, L = 40 trials, 300 generations, genes p and lt,
tournament 3) except for the four red-team fixes:
- **A, requirement leak.**
  - The rule now has continuous magnitudes (signs uniform, |w_f| half-normal(1)).
  - The rule code is bit-plane: plane 0 holds the signs of features 0..15; planes 1..3 hold the magnitude bits of
    |w_hat| as 8 equal-probability bins of the prior.
  - Rule capacity is F·Q = 64 bits, and every bit up to 64 adds information.
  - A sign-only feature decodes to the prior median magnitude, so nothing decodes to the truth by convention.
- **E1, p neutral.** Memo entries (7 bits: item index + sign) are the sender's item-value estimate minus what the
  receiver's DECODED rule predicts. More rule bits shrink what the memo must carry, so p trades rule against memo at
  every k <= 64. At k = 128 the rule is full for p >= 0.5 (disclosed; k128 is descriptive only).
- **C, content-free control.** ctrl foreign: the focal children receive real messages, in the same code and at the
  same k, from a donor population evolving in parallel in an independent world. Same statistics, no information
  about the focal world. This is still not "zero information": a wrong-world rule can mislead. E1-6 is a sanity
  check and is labelled as one.
- **E2, ceiling.**
  - TC is the best of a trust grid (ln 3, 10, 30, 100, 1e4) with the true w as the message.
  - It shares common random numbers with the transfer test: one generator per transfer map, re-seeded identically
    for every evaluation.
  - TC is identical in every arm for a tag (smoke gate: paired difference exactly 0).

**Arms (12) x 30 paired seeds (tags _b2e00.._b2e29; same tag = same world):**
- k0, k4, k8, k16, k32, k64, k128, kinf (evolved p);
- k64p1 and k64p25 (p fixed 1.0 / 0.25);
- f16 and f64 (foreign).

**Readouts per tag:**
- TR = transfer reward at generation 299 (3 unseen maps, rule part only);
- TC;
- NT = (TR − TR_k0) / (TC − TR_k0);
- R, p, lt = means over generations 200–299.

**Dev seeds _dev0, _dev1 (excluded from every result).** Paired contrasts, dev0 / dev1:

| contrast | dev0 | dev1 |
|---|---|---|
| TR k64p1 − k16 | +0.174 | +0.058 |
| R kinf − k64p1 | +0.031 | +0.025 |
| TR k64p1 − kinf | +0.014 | +0.019 |
| TR k64p1 − k64 | +0.044 | +0.014 |
| TR f16 − k0 | −0.054 | −0.115 |

f16 trust fell to lt −0.5 and −2.7. Evolved p at k64 was 0.82–0.85, with about 1 memo entry.

**Predictions (paired bootstrap 95% CI, B = 10000, seed 12345; probabilities set after the 2 dev seeds):**
- E1-1 (manipulation check that E1 failed by construction): TR(k64p1) − TR(k16) > 0, CI lower bound > 0.
  Transfer keeps rising past the sign requirement once the code can carry more. 0.9
- E1-2: mean NT rises strictly over k = 4, 8, 16, 32, 64 (evolved p). 0.55
- **E1-3 (PRIMARY: train/transfer dissociation).** kinf − k64p1 training R > 0 with CI lower bound > 0, AND
  k64p1 − kinf transfer TR > 0 with CI lower bound > 0. 0.45
- E1-4: TR(k64p1) − TR(k64) > 0, CI lower bound > 0 (evolved allocation costs transfer: mutation load on p and/or
  memo spending). 0.6
- E1-5 (partly mechanical; labelled): R(k64p25) − R(k16) > 0, CI lower bound > 0 (memo entries help on the
  training map). 0.8
- E1-6 (sanity; labelled):
  - lt below the founder value ln 10 in f16 and f64;
  - TR(f16) − TR(k0) mean < 0.02, with CI upper bound < 0.05.
  0.85
- E1-7 (sanity; labelled): no run has TR > TC. 0.8

**Readings registered now.**
- E1-3 HIT: a wide channel lets selection on the training map buy memorisation at the expense of transfer, while a
  64-bit channel keeps rule-like content. This is the GI_EXPERIMENTS hypothesis in its relative form.
  - Caveat registered now: kinf differs from k64p1 in capacity AND in code (floats vs quantised medians), so
    quantisation acting as a regulariser is a rival reading. It is not separated in this batch.
- E1-3 MISS on the R half: the memo buys nothing even at full capacity.
- E1-3 MISS on the TR half: no transfer cost from memorisation at this scale.

## 3. E3b: does cheater detection evolved under natural adversity transfer to an unseen trust game?
**Model.** The E3 build unchanged (58-gene net, the same genome in every world, village A, trust game B, mix C,
frozen test against the held-out zoo: always-defect, TFT, fake signaller, reformed cheater, honest cooperator),
plus three additions:
- **PERSIST:** partnerships persist while both accept; a refusal dissolves the pair (walk-away; Aktipis 2004).
- **BREAK_P:** exogenous pair turnover.
- **detect_gap_fam:** refusal of known offenders minus refusal of FAMILIAR non-offenders, which removes E3's
  familiarity confound.

**Arms (6) at 2 settings x 30 paired tags (_b2t00.._b2t29):** A, B, C, Ashuf, Bshuf, Anc (carrier 0).
- Setting e3b: PERSIST only.
- Setting e3b5: grid row c5, i.e. PERSIST, BREAK_P 0.2, STEAL_MAX 1.0, FINE 0.5, P_DET0 0.1.

The two settings are run because calibration failed:
- e3b is the only viable cooperative village;
- e3b5 is the setting with the most theft that kept some villages alive.

**Primary readout (new): discrimination** disc = send to the honest cooperator − mean send to {fake, always-defect}
in the frozen test. That is cheater detection proper. E3's "exploit" alone rewards blanket distrust: a population
that sends 0 has exploit 0.

**Predictions (EXPLORATORY; scored identically at both settings):**

| ID | Prediction | Probability |
|---|---|---|
| E3-1 | disc A − B > 0, CI lower bound > 0 | 0.3 |
| E3-2 | disc A − random genomes > 0, CI lower bound > 0 | 0.3 |
| E3-3 | disc A − Ashuf > 0, CI lower bound > 0 | 0.2 |
| E3-4 | the test-time shuffle lowers disc more for A than for random genomes | 0.2 |
| E3-5 | pay_all C − A > 0, CI lower bound > 0 | 0.4 |
| E3-6 | disc A − Anc > 0, CI lower bound > 0 | 0.2 |
| E3-7 | A detect_gap_fam > 0.02 with CI lower bound > 0 | 0.1 |

## 4. E3b calibration (full record: designs/b2_e3b_calibration.md; throwaway seeds _cal_b2s1..3)
- **Try 0 (PERSIST only).** Cooperation bootstraps: alive 0.74–0.79 vs 0.00–0.07 without persistence, and fair
  share 0.25–0.28 vs 0.04–0.06. But nobody leaves (refuse about 0.01), theft is rare and detect_gap_fam is about 0.
  Evolved agents are naive in the test (exploit 0.60–0.70 vs random 0.25).
- **Grid c1–c6 (BREAK_P 0.2/0.5, theft 0.5/1.0, P_DET0 0.3/0.1).** 0/3 seeds pass in every setting. Villages fall
  into one of two attractors:
  - cooperative and naive (refuse about 0, alive 0.55–0.69);
  - collapse (refuse 0.9+, everyone dead).
  - detect_gap_fam is ≤ 0.031 in all 17 seed-runs that have a value and negative in 14. The 18th (c2 s2)
    collapsed with no known offender left to measure.
- **Verdict by the declared rule: FAIL.** The main grid runs as EXPLORATORY.
- **Mechanism hypothesis (not tested):**
  - Persistence makes fair sharing pay through the partner's survival (a stakeholder effect), not through
    detection.
  - Conditional refusal pays only in the future and costs now, so it is not reached from random genomes.

## 5. Schedule, hosts and gates
- **E1b:** nucbox only, 36 jobs (12 arms x 3 blocks of 10 tags), about 1–2 min each.
- **E3b:** msi only, 36 jobs (2 settings x 6 arms x 3 blocks), about 2 min each.
- PIT runs nothing. Each class is in one queue with one pool. Expected wall time is under 1 hour.

## 6. Determinism gate (12-02)
- **E3b on msi:** rerunning cal_c5 gives log.csv and test_summary.csv byte-identical to the first run. msi is
  deterministic for E3b.
- **E1b, nucbox vs laptop: NOT identical.** First-generation R differs at the 3rd decimal. Same numpy 2.5.5 and
  OpenBLAS 0.3.34 on both hosts, so the cause is CPU-specific kernels in the batched solve.
  - A nucbox rerun reproduces nucbox's own transfer.csv byte for byte.
  - **E1b therefore runs on nucbox only.** For numpy-BLAS sims, the AMD "class" is not one class.
  - This does not affect j2live (torch), whose AMD-class identity was re-verified in batch 1.

## 7. Scorer gate (12-02; b1 deviation D1 fix)
- All 72 jobs ran as a 6-generation smoke on the real tags, and b2_score.py scored every part with no missing
  readout. The smoke outputs were deleted.
- TC identity: paired difference 0.0 exactly; TR > TC in 0 runs.
- The real tags were used, at 6 of 300 generations, only to exercise the scorer. Disclosed.

## 8. Related work (G25, 12-02; standard web search plus prior notes)
- **E1b.**
  - Transmission fidelity is the classic ratchet variable (Lewis & Laland 2012; fidelity thresholds in
    cumulative-culture models).
  - Iterated learning: bottlenecks force compressed, compositional structure (Kirby et al.).
  - Cook et al. 2024 (NeurIPS), "Artificial Generational Intelligence": accumulation across RL generations, with
    no bandwidth axis.
  - No model found that varies message SIZE in bits and measures a train/transfer dissociation.
  - Novelty: moderate.
- **E3b.**
  - Walk-away / partner choice favours cooperation (Aktipis 2004, 2011; repeated games with partner choice, PLoS
    Comput Biol 2025; biological markets, Noë & Hammerstein).
  - Cheater detection and one-shot discrimination as an evolved architecture (Delton et al. 2011).
  - Melting Pot (Leibo et al. 2021) tests generalisation to unseen co-players.
  - No study found that evolves agents in a resource world and tests them frozen against a held-out trust-game zoo.
  - Novelty: moderate as designed. Given the calibration failure, the reportable result is likely the negative
    one: persistence buys cooperation without detection.

## 9. After the runs
- One digest to the lead per experiment, in the requested format (hypothesis, setup, metric, baseline, result,
  caveats; known vs novel; mechanism hypotheses only).
- Deviations go in a separate dated file.
- Account-2 red team before any paper.
