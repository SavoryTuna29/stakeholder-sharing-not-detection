# Batch 13 results (scored 2026-12-03 02:16:39 PIT clock): GATE FAILED, so INVALID as a confirmatory test; exploratory only

## Gates
- **Hashes:** all OK.
- **Runs:** 540 of 540; every population ran the same e4j_sim.py (code_crc32 4252620393, msi).
- **Manipulation gate** (registered: designs/mancheck_b13.json): **FAILED.**
  - All fields pass. g vs fixg and salt vs salt: 0 identical pairs.
  - g vs inert: salt r1 has 2 non-exempt byte-identical pairs (_b4g15, _b4g41), above the registered tolerance of
    2% (at most 1 of 60). Salts r2 and r3 pass.
  - Both units are near-total refusers (min refusal 0.91 and 0.95), with trigger rates just above the registered
    exclusion threshold: 1.9e-3 and 1.5e-3, against 1e-3. This is the same mechanism as batch 12's _b4g56. The
    trigger fires so rarely that no decision flips, but often enough to escape the exclusion.
  - Per the prereg, batch 13 is **reported as invalid** as a confirmatory test. The threshold and tolerance are not
    changed after the fact.
- **Lesson for future gene-insertion designs:** a trigger threshold of 1e-3 is too low. The minimum trigger rate
  should be set where a weak gene can actually flip decisions (≥ 1e-2 would have caught all identical units here
  and in batch 12). Alternatively, register the exclusion directly on the arms being byte-identical.

## EXPLORATORY ONLY: the frozen scorer's output (registered exclusion: 7 units dropped; 59 populations kept)
| ID | Contrast | Mean [95% CI] | pos | Scorer verdict |
|---|---|---|---|---|
| P-1 | GCg − GCfixg > 0 | +0.211 [+0.148, +0.271] | 51/59 | HIT |
| P-2 | GCg − GCinert < 0 | −0.084 [−0.159, −0.010] | 22/59 | HIT |
| P-3 | GCfixg − GCinert < 0 | −0.295 [−0.370, −0.223] | 7/59 | HIT |
| E-1 | 90% CI of GCg − GCinert within ±0.05 | −0.084 [−0.149, −0.022] | – | miss |
- Without exclusion: P-1 +0.201 [+0.140, +0.259]; P-2 −0.074 [−0.142, −0.007]; P-3 −0.275 [−0.343, −0.208].
- Cells: GCg 0.282, GCfixg 0.071, GCinert 0.366.

## Reading (exploratory)
- With persistent partners, a gene that refuses on WRONG gossip is clearly purged (replicates batch 12 GC).
- A gene that refuses on TRUE gossip sits about 0.08 below drift. It is weakly selected against, not neutral, with
  3 replicates per population. Batch 12 GC (exploratory, 1 replicate) gave −0.0001 [−0.131, +0.131], which is
  compatible.
- Together with batch 12 RG (confirmatory, −0.306): acting on gossip to refuse is not favoured in either evolved
  environment. It is mildly costly with persistent partners and strongly costly with random ones.
