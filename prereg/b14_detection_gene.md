# Batch 14: does a heritable own-record cheater-detection gene spread? PRE-REGISTRATION
(written from 01:38:18 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b14_detection_gene.sha256)

Standing OK. Paper 7: cheater detection (refusing partners on one's own record of their bad acts) never evolved.
Batch 11 (exploratory, fixed genomes): planting that rule is costly in both evolved environments. Batch 14 asks the
selection version, the analogue of batch 12 with the own-record trigger: from the evolved populations, does a
heritable detection gene spread, or is it purged relative to drift?

**Disclosure.**
- Written after batch 11 (own rule costly: GC −0.196 at s 0.05; RG −0.165) and batch 12/13 designs.
- The trigger threshold was set after a 5-generation inert pre-run of all 160 source populations (salt _pre) gave
  these own-trigger rates:
  - GC: median 0.79; 6 of 60 populations below 1e-3 (three at 0).
  - RG: median 0.67; minimum 0.16.
- A 3-generation smoke run of all 56 jobs exists. It was used only for the manipulation check and a scorer dry run;
  its 3-generation gr values are not informative of the 100-generation readout. No 100-generation batch 14 run
  existed when this was written.

## G25
Not a new idea: the selection version of batch 11's own-record rule (related work in paper 7 §8, b1/b2 G25 notes).

## Simulator
e4k_sim.py = e4j_sim.py (frozen in batch 13) plus GR_TRIG:
- 0 = gossip trigger (e4j exactly);
- 1 = the gene acts when X[:,1] > 0, i.e. the agent's own decayed record of the partner's bad acts is non-zero.
trig_frac counts the active trigger. Verified before freezing: with GR_TRIG 0, log.csv, test.csv and
test_summary.csv are byte-identical to e4j (2 populations, 20 generations); GR_TRIG 1 changes the log; config
records GR_TRIG.

## Arms and runs
- Both arms: gene carried, GR_TRIG 1, 100 generations from generation-300 genomes (founders gr 0.2 in 10%).
  - own: the gene is active.
  - inert: GR_INERT, the drift baseline.
- GC: persistent partners, link intact, clean gossip K 8 σ 0. Source: batch 4 GC _b4g00.._b4g59. Salts _k1, _k2,
  _k3.
- RG: random partners, link cut (NODEATH, INV_FREE), same gossip. Source: batch 9 RG _b9g00.._b9g99. Salt _k1.
- 56 jobs of 10 populations (runs/b14_queue_pit.json). **Host:** PIT only (amd-3), pinned.

## Readout and exclusion (scorer b14_score.py)
- **Unit:** (source population, salt).
- **gr_late:** mean over generations 80–99 of the population mean of max(0, gr).
- **trig:** mean trig_frac over generations 0–99 of the unit's own-arm run.
- **Registered exclusion:** a unit with trig < 0.001 is dropped from both arms and listed.
- **Aggregation:** per source population, the mean over its remaining units.
- **Statistics:** paired bootstrap over source populations, B 10000, seed 12345 (fresh rng per world). HIT =
  registered direction with the 95% CI excluding 0. Secondary: no exclusion.

## Predictions
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | GCown − GCinert < 0 | with persistent partners, a detection gene is purged relative to drift | 0.8 |
| **P-2 (primary)** | RGown − RGinert < 0 | with random partners, it is purged | 0.85 |
No undefined state is registered; anything missing stops the scorer (readout_guard).

## Manipulation check (registered; mancheck.py)
- **Smoke, before freezing** (designs/mancheck_b14_smoke.json, 3 generations): PASSED.
  - All fields (GR_GENE, GR_TRIG 1, GR_INERT, SEED_SALT, GOSSIP_MODE 0, PERSIST) are right in all 560 smoke
    runs.
  - own vs inert: 1–2 of 60 identical per GC salt, 0 of 100 in RG, after registered low-trigger exemptions.
  - Salt vs salt: 0 identical.
- **Gate, before scoring** (designs/mancheck_b14.json, 100 generations):
  - all fields;
  - salt vs salt strict;
  - own vs inert at most 2% identical pairs per salt/world, after exempting registered low-trigger units.
  - Identical non-exempt units stay in the scorer (biasing toward the null).
  - On FAIL, the failing world's contrast is reported as invalid, not scored.
