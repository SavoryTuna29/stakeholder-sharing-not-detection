# Batch 18 (batch 15 Stage B): does parasite discrimination evolve in established villages, and does gossip help? PRE-REGISTRATION
(written from 03:15:27 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b18_detection_evolves.sha256)

**Read first.**
- Batch 15's registered calibration criterion FAILED. In no setting did a planted refusal rule invade (b15 doc,
  Stages A and A2): planted own-record refusal was strongly costly everywhere (s 0.2: −0.58 to −0.82), because the
  own bad-act record also flags productive residents who returned unfair shares.
- This batch tests discrimination EVOLVING in ESTABLISHED cooperative villages (batch 4 GC populations at
  generation 300), NOT from scratch. From scratch, free-riding parasites stop cooperation from booting up at all
  (Stage A).
- Approved by the lead (12-03) with the frozen-genome control and the registered cue analysis.

**Disclosure.** Exploratory A2 (source populations _b4g00.._b4g09, setting A2p10s10): para_gap rose 0.088 → 0.175 and
para_gap_nk 0.096 → 0.190 over 100 generations. A cue-analysis validation on those populations gave importances (gen
100): sig 0.10, ni 0.09, energy 0.04, gn 0.02, rep 0.01, gp −0.03. A 3-generation smoke of all 40 jobs was used for the
manipulation check and scorer dry runs.

## Simulator: e4n_sim.py = e4m_sim.py (frozen in batch 17) + FREEZE_G
FREEZE_G: no reproduction; the same genomes play every generation. Verified: with FREEZE_G off, log, test and summary
files equal e4m byte for byte; frozen genomes are unchanged at generation 20, evolving ones are not.

## World and arms
- **World:** setting A2p10s10, unchanged from b15. 10 parasites (invest 0, return 0, always steal up to 1.0, fake
  "trustworthy" signal, never refuse) added to 50 residents. Persistent partners, partner choice, clean complete
  gossip K 8 σ 0, 100 generations.
- **Start:** generation-300 genomes of batch 4 GC _b4g10.._b4g59 (50 source populations, disjoint from A2's
  _b4g00..09), as copied to msi in batch 13 (sha256 890e3a7a…).
- **Arms:**
  - Bon: gossip on (MODE 0).
  - Bfix: partner-fixed shuffled gossip (MODE 3; as stable as true gossip, no information about the partner).
  - Boff: gossip off (MODE 1).
  - Bfrz: gossip on, FREEZE_G (genomes cannot evolve).
- Salts _u1, _u2 (2 replicates per source population). 400 populations in 40 jobs (runs/b18_queue_msi.json).
- **Host:** msi only (intel-1), pinned.

## Readouts (b18_score.py), per unit (source population, salt)
- early / late = mean para_gap over generations 0–9 / 90–99; rise = late − early.
- nk_late = mean para_gap_nk over generations 90–99 (refusal of parasites minus residents among partners the focal
  has no own record of as offenders).
- Registered undefined state: all rows NaN (no such encounter); the unit is dropped from contrasts that need it,
  and listed.
- Per source population: the mean over its defined units. Paired bootstrap over the 50 source populations, B 10000,
  seed 12345.

## Predictions
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | rise: Bon − Bfrz > 0 | discrimination rises with EVOLUTION, beyond any change in village state | 0.75 |
| **P-2 (primary)** | nk_late: Bon − Bfix > 0 | gossip helps refuse parasites without one's own record | 0.35 |
| P-3 | nk_late: Bon − Boff > 0 | same, against no gossip | 0.35 |
| P-4 | rise(Bon) > 0 (one-sample) | discrimination rises over 100 generations | 0.85 |
HIT = registered direction with the 95% CI excluding 0.

## Secondary: cue analysis (method fixed here; b18_cues.py + b18_cues_score.py)
- **Input:** Bon arm, salt u1, 50 populations, at generation 0 and generation 100.
- **Procedure:**
  - Play one village generation (rng seed 9000 + i, side stream 9500 + i) with parasites appended.
  - Record every stage-1 (refuse-step) decision with a resident focal: the 6 inputs and the partner type.
  - gap = mean policy REF probability toward parasites minus toward residents.
  - Importance of input k = gap − gap with input k permuted across rows (rng 4242 + k + 10 i).
- **Reported:** mean importance per input (gp, gn, ni, sig, rep, energy) with bootstrap CI over populations, at
  each generation, and the paired change. Descriptive; no verdict.

## Manipulation check (designs/mancheck_b18.json)
- **Smoke, before freezing** (designs/mancheck_b18_smoke.json, 3 generations, 400 populations): PASSED.
  - All fields right: PARA_N 10, PARA_STEAL 1.0, PARA_SEND 0.0, SEED_SALT, PERSIST, GOSSIP_MODE per arm,
    FREEZE_G per arm.
  - Bon vs Bfrz, Bfix and Boff: 0 identical pairs.
  - u1 vs u2: 0 identical pairs.
- **Gate, before scoring:**
  - all fields;
  - Bon vs Bfrz and u1 vs u2 strict;
  - Bon vs Bfix and Bon vs Boff at most 2% identical per salt. Reason: a population with no negative gossip input
    at all would be unchanged by the gossip mode; such units are listed.
  - On FAIL, the failing contrast is reported as invalid.
