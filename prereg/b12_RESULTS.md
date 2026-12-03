# Batch 12 results: does a heritable gossip-refusal gene spread? (scored 2026-12-03 00:43:06)

Prereg designs/b12_gossip_gene.md (frozen a897426; sha256 check OK). Deviations and addenda: b12_deviations.md A1–A3.

## Gates
- **Manipulation check** (`mancheck.py designs/mancheck_b12.json`): every field is present in all 480
  populations.
  - RG passes strictly: 0 of 100 pairs identical for g vs inert and for g vs fixg.
  - GC: 1 of 60 identical (_b4g56). Batch 12's own A2 check showed this is **not** clipping: the trigger is almost
    absent in that population. Under the lead's rule (A3) **GC is INVALID as a confirmatory result** and is reported
    below as EXPLORATORY only.
- **Code:** every population ran the frozen e4i_sim.py. The CRC differs between hosts (PIT 451620437, msi
  477601597) only because of line endings: the msi file is the same source with CRLF; the LF-normalised sha256 is
  identical.
- **RG outputs:** the pool fetches only the merged files, so the per-population dirs were fetched from msi
  afterwards for the check. The scorer reads only the merged log.csv.

## Confirmatory (RG: random partners, link cut; n = 100 populations; paired bootstrap B 10000)
| ID | Contrast | Mean | 95% CI | pos | Verdict |
|---|---|---|---|---|---|
| P-3 | RGg − RGinert < 0 | −0.306 | [−0.391, −0.228] | 13/100 | **HIT** |
| P-4 | RGg − RGfixg > 0 | +0.0001 | [−0.003, +0.004] | 47/100 | miss (null, tight) |

gr_late cells: RGg 0.0055, RGfixg 0.0054, RGinert 0.312 (all start at 0.02).
- With random partners the gene is purged (0.020 → 0.005 by generation 99), while drift alone takes the inert copy
  to 0.33.
- Whether gossip is informative makes no difference: RGg ≈ RGfixg, with a CI of about ±0.003. The cost of acting
  on gossip in RG does not depend on the gossip being true.
- Exploratory, same rng: RGfixg − RGinert −0.306 [−0.391, −0.226].

## EXPLORATORY ONLY: GC (persistent partners, link intact; gate failed, see A2/A3)
Mechanism behind the failed gate, verified by the A2 instrumented re-run (log byte-identical to the shipped one):
in _b4g56 the gossip input is non-zero in 38 of 411,076 policy rows. The gene fired in 2 rows (4 in fixg), never
clipped (base REF 0.88–0.90), and no sampled decision flipped. The population refuses nearly every encounter, so
there are almost no bad acts to gossip about.

| Contrast (registered ID) | all 60 | without _b4g56 (n 59) |
|---|---|---|
| GCg − GCfixg (P-1) | +0.223 [+0.135, +0.313], 50/60 pos | +0.227 [+0.135, +0.321], 50/59 |
| GCg − GCinert (P-2) | −0.0001 [−0.131, +0.131], 30/60 | −0.0001 [−0.132, +0.130], 30/59 |
| GCfixg − GCinert (unregistered) | −0.223 [−0.326, −0.125], 15/60 | −0.227 [−0.332, −0.124], 15/59 |

Reading (exploratory): with persistent partners, a gene acting on TRUE gossip behaves like drift (0.290 vs 0.290;
the CI is wide, ±0.13, so this does not show neutrality), while one acting on WRONG gossip is purged
(0.067). Excluding _b4g56 changes nothing material.

## What this changes
- Consistent with paper 7 and batch 11: gossip-conditioned refusal is not favoured.
- Without persistent partners (RG), refusing on gossip is selected against **even when the gossip is accurate**
  (confirmatory).
- With persistent partners (GC), accurate gossip makes the gene roughly drift-neutral, and wrong gossip makes it
  costly (exploratory only).
