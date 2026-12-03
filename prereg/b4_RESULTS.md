# Batch 4 results: gossip in the stakeholder village (scored 2026-12-02, 7:36 pm)

Prereg: designs/b4_gossip.md, frozen at c7b042f; all 6 hashes re-checked OK before scoring. 36 of 36 jobs ran on PIT
(amd-3), 7:15-7:35 pm, 0 failures. Scorer: `python b4_score.py` unchanged -> runs/b4_score.json.

## Verdicts
| ID | Contrast | Mean [95% CI], n, seeds > 0 | Verdict |
|---|---|---|---|
| **G-1 (primary)** | rep: GC − GCshuf | −0.011 [−0.027, +0.006], 59, 23 | miss |
| G-2 | rep: GC − GN | +0.007 [−0.005, +0.019], 60, 30 | miss |
| G-3 | rep: G0 − GN | −0.003 [−0.012, +0.006], 60, 35 | miss |
| G-4 | rep: GC − G0 | +0.009 [−0.002, +0.022], 60, 29 | miss |
| G-5 | dgf(GC) > 0.02 | −0.016 [−0.033, −0.003], 60 | miss |
| **G-6 (primary)** | ret: GC − GCC | +0.147 [+0.102, +0.195], 58, 44 | **HIT** |
| G-7 | ret: GCC − GNC | +0.016 [−0.017, +0.050], 60, 37 | miss |
| G-8 | ret: GN − GCC | +0.137 [+0.100, +0.177], 59, 52 | **HIT** |
| G-9 | disc: GC − GN | +0.021 [−0.013, +0.057], 60, 32 | miss |

Undefined (registered state, excluded from that readout only): rep 6 runs (GCshuf_b4g31, GCC_b4g02/41/44,
GNC_b4g27/38), ret 10 runs (collapsed villages: G0 x4, GN x1, GC x2, GCshuf x3), dgf 1 (GCshuf_b4g31), disc 0. No
contrast fell below the 30-seed floor.

## Reading
- **Cheap, clean, complete gossip is not used to refuse bad-reputation partners.** The primary information contrast
  has the wrong sign (G-1). Neither the off control nor the noisy-gossip baseline differs (G-2, G-3, G-4). Own-record
  detection does not evolve either (G-5, slightly negative, as in batches 2 and 3). The held-out zoo test shows no
  transfer (G-9).
- **The stakeholder link still dominates sharing.** With clean gossip, cutting the link lowers the returned share
  from 0.25 to 0.11 (G-6). Removing gossip costs nothing (GN 0.25 vs GC 0.25), while removing the link costs 0.14
  (G-8). Clean gossip does not rescue sharing once the link is cut (G-7).
- Not near a threshold: G-1's CI upper bound is +0.006 with a negative mean, and G-6/G-8 clear zero by about 0.1. No
  cross-class rerun is needed by the rule in the prereg.

## Exploratory, post hoc (not predictions)
- Gossip changes overall behaviour without targeting it: refusal is 0.10 with gossip off (GN) vs 0.18-0.21 with
  gossip on (G0, GC) and 0.14 with shuffled gossip; theft attempts are 0.07 (GN) vs 0.12-0.15. *Hypothesis:* the
  rep input acts as a noisy drive on the refuse and take outputs rather than as information about the partner.
- With the link cut (GCC, GNC), refusal is about 0.01 and theft about 0.65-0.68: the batch 3 pattern (PC) reproduces
  on fresh seeds.
- rep_gap is highest in the link-cut arms (0.05 in both GCC and GNC, with or without gossip), so that difference is
  not gossip use either.

## Consequence for the research line
Three batches now point the same way: in this village, what holds cooperation up is interdependence (the partner's
future usefulness), not information about the partner, even when that information is free, complete and exact. A
policy that could use it does not evolve to. Candidate explanations for a follow-up (not tested): with persistent
partnerships most encounters are with a partner already vetted by staying together, so reputation adds little;
refusing a bad-reputation partner forfeits a hunt that needs two; selection on a 58-gene policy is too weak at
N = 50.
