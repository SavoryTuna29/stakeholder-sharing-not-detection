# Batch 9: clean gossip with random partners (paper 7 follow-up). PRE-REGISTRATION (written from 21:39 PIT clock;
freeze time = the git commit that adds designs/b9_random_partner_gossip.sha256)

Chosen under the lead's standing OK. Follows paper 7 (Studies 3 and 3b: clean gossip is not used to refuse cheats
with persistent partners). Untested candidate explanation in paper 7: with persistent partners most encounters are
with a partner already kept, so reputation adds little. Here partners are re-drawn at random every round, so most
encounters are with partners the agent has little record of, and theft is common once the link is cut (batch 3 RC:
theft about 0.65). If reputation is redundant only because of persistence, clean gossip should be used here.

## Design
`e4h_sim.py` (frozen in batch 7, hash in b7_fixed_shuffle.sha256). Village, PERSIST = 0 (random re-pairing each
round), stakeholder link cut (NODEATH = 1, INV_FREE = 1; villages cannot collapse), 300 generations.
| Arm | Gossip |
|---|---|
| RG | clean and complete (K 8, σ 0) |
| RGfix | clean, about a fixed wrong group-mate per partner (GOSSIP_MODE 3) |
| RN | off |
Seeds: fresh tags _b9g00.._b9g99 (100 per arm, paired), 30 jobs of 10 seeds. Host: PIT (amd-3), pit_run.sh, Phase B
(cap 10, my reservation floor 14 GB). No pilot (batch 7 machinery).

## Predictions (frozen; scorer b9_score.py = the batch 7 scorer with these arms; same readouts, window 200-299,
undefined-state rule, paired bootstrap B 10000 seed 12345; HIT = mean > 0 and CI lower > 0; UNRESOLVED if fewer
than 50 of 100 paired seeds)
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **R-1 (primary)** | rep_gap RG − RGfix > 0 | with random partners, clean gossip is used to refuse others' known cheats | 0.4 |
| R-2 | rep_gap RG − RN > 0 | the same against gossip off | 0.4 |
Exploratory (no verdict): refusal and theft RG − RGfix; returned share RG − RN.

Reading: R-1 HIT -> paper 7's "persistence makes reputation redundant" candidate gains support (gossip is used when
partners are strangers). R-1 MISS -> gossip goes unused even among strangers; the redundancy explanation is
unlikely, and the remaining candidates (refusal forfeits a needed hunt; weak selection) stand.
