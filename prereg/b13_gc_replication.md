# Batch 13: confirmatory GC replication of batch 12 with a registered trigger-rate exclusion. PRE-REGISTRATION
(written from 00:48:39 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b13_gc_replication.sha256)

Standing OK. Batch 12's GC arm failed its manipulation gate (b12_deviations A2/A3): one population (_b4g56) never
triggers the gene. Its GC results are exploratory only. The lead (12-03) asked that gene-insertion designs register
a minimum trigger rate in advance. Batch 13 re-asks batch 12's GC questions confirmatorily, with that rule and three
independent replicates per source population.

**Disclosure.** These predictions were written after seeing batch 12's exploratory GC results:
- g − fixg +0.223 [+0.135, +0.313];
- g − inert −0.0001 [−0.131, +0.131];
- fixg − inert −0.223.
The threshold below was chosen after an e4j re-run of batch 12's 60 GC populations (GCg arm, salt "") gave this
trigger-rate distribution: minimum 4.7e-5 (_b4g56), next 3.6e-3, median 0.042, maximum 0.66. No batch 13 run with
100 generations existed when this was written. A 3-generation smoke run of all 54 jobs (PIT) exists; it was used only
for the manipulation check and a scorer dry run.

## G25
Not a new idea: an internal replication of batch 12 (related work as in paper 7 and b4_gossip.md).

## Simulator
e4j_sim.py = e4i_sim.py (frozen in batch 12) plus two additions:
- **SEED_SALT** (string appended to the tag before hashing the seed);
- **log column trig_frac**: the fraction of policy rows in the generation's village where the gossip input is < 0.
  Frozen tests are not counted.
Verified before freezing: with SEED_SALT "", every pre-existing log column of _b4g55 and _b4g56 (100 generations)
equals the shipped batch 12 GCg logs; trig_frac is 0.107 vs 4.7e-5.

## Arms and runs
- World GC: persistent partners, link intact, clean complete gossip (K 8, σ 0), 100 generations.
- Start: the 60 batch 4 GC populations (generation 300), the same files as batch 12. Copied to msi; the sha256
  over all 60 files matches the PIT copies (890e3a7a…).
- Arms: GCg (gene active), GCfixg (gene active, gossip about a fixed wrong agent, GOSSIP_MODE 3), GCinert (gene
  carried, no effect).
- Salts _r1, _r2, _r3: 3 replicates × 60 populations × 3 arms = 540 runs in 54 jobs (runs/b13_queue_msi.json).
- **Host:** msi only (intel-1), determinism class pinned.

## Readout and exclusion (scorer b13_score.py)
- **Unit:** (source population, salt).
- **gr_late:** mean over generations 80–99 of the population mean of max(0, gr).
- **trig:** mean trig_frac over generations 0–99 of the unit's GCg run.
- **Registered exclusion:** a unit with trig < 0.001 is dropped from every arm and listed.
- **Aggregation:** per source population, the mean over its remaining units; a population with no units left is
  dropped.
- **Statistics:** paired bootstrap over source populations (the cluster), B 10000, seed 12345.

## Predictions
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | GCg − GCfixg > 0 | the gene does better on true than on wrong gossip | 0.9 |
| **P-2 (primary)** | GCg − GCinert < 0 | an active gene acting on true gossip is selected against | 0.2 |
| P-3 | GCfixg − GCinert < 0 | acting on wrong gossip is selected against | 0.9 |
| E-1 | 90% CI of GCg − GCinert inside ±0.05 | acting on true gossip is close to drift (equivalence) | 0.35 |
- HIT for P-1 to P-3 = registered direction with the 95% CI excluding 0.
- Secondary: the same contrasts with no exclusion.
- No undefined state is registered; anything missing stops the scorer (readout_guard).

## Manipulation check (registered; mancheck.py)
- **Smoke, before freezing** (designs/mancheck_b13_smoke.json, 3 generations): PASSED.
  - Every field (GR_GENE, GR_INERT, GOSSIP_MODE, SEED_SALT) is present with the right value in all 540 smoke runs.
  - g vs fixg: 0 identical pairs.
  - Salt r1 vs r2 and r2 vs r3: 0 identical pairs.
  - g vs inert: 5–9 of 60 identical per salt. In 3 generations the gene, carried by 10% of agents at gr 0.2, rarely
    flips a decision, so the smoke tolerance is 20%.
- **Gate, before scoring** (designs/mancheck_b13.json, 100 generations):
  - all fields;
  - g vs fixg and salt vs salt: strict (0 identical pairs);
  - g vs inert: at most 2% identical pairs per salt (1 of 60), after exempting units under the registered trigger
    exclusion (they are excluded from scoring anyway).
  - Rationale for 2%: a weak, stochastic manipulation can, by chance, leave a population with a non-trivial trigger
    rate unchanged.
  - Identical non-exempt units are listed and stay in the scorer (biasing toward the null).
  - If the gate fails, batch 13 is reported as invalid.
