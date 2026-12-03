# Batch 7: partner-fixed shuffled gossip (paper 7, Study 3 control). PRE-REGISTRATION (written from 21:05 PIT
clock; freeze time = the git commit that adds designs/b7_fixed_shuffle.sha256)

Chosen under the lead's standing OK (12-02 evening). Addresses paper 7 red-team review 1, M4: batch 4's shuffled
control (GCshuf) redraws its gossip target at every encounter, so it changes the input's stability as well as its
content, and its populations evolved a different regime. Pre-registered after batch 4 and its review were known.

## Design
`e4h_sim.py` = `e4g_sim.py` (frozen in batch 4) + GOSSIP_MODE 3: within a generation, focal A meeting partner B always
receives the clean gossip about the same wrong group-mate C = P[A, B] (P a per-generation derangement of A's
group-mates, C ≠ A, C ≠ B, drawn from the side stream). Modes 0-2 are byte-identical to e4g_sim.py (checked, modes 0
and 2, 4 generations, log.csv and test.csv). test_e4h.py: 4/4 pass (target never A or B, fixed within a generation,
main stream unchanged, and with zero weight on the rep input mode 3 equals mode 0).

Arms (village, PERSIST = 1, 300 generations, stakeholder link intact):
| Arm | Gossip |
|---|---|
| GC | clean and complete (K 8, σ 0), as batch 4 |
| GCfix | clean and complete, about a fixed wrong group-mate per partner |
| GN | off |
Seeds: fresh tags _b7g00.._b7g59 (60 per arm, paired). 18 jobs of 10 seeds. Host: PIT only (amd-3), pit_run.sh.
No pilot (batch 4 machinery; only the target rule is new).

## Predictions (frozen; scorer b7_score.py = the batch 4 scorer with these arms; same readouts, window 200-299,
undefined-state rule, paired bootstrap B 10000 seed 12345; HIT = mean > 0 and CI lower > 0; UNRESOLVED if fewer
than 30 of 60 paired seeds)
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **F-1 (primary)** | rep_gap GC − GCfix > 0 | clean gossip is used for refusal, against a control with the same input stability | 0.2 |
| F-2 | returned share GC − GCfix > 0 | gossip content supports sharing | 0.25 |
| F-3 | rep_gap GC − GN > 0 | replication of batch 4's G-2 on fresh seeds | 0.3 |
Exploratory (no verdict): refusal and theft GCfix − GC.

Reading: F-1 MISS replicates the paper 7 headline with the reviewer's better control. F-1 HIT would mean batch 4's
GCshuf comparison hid a real effect.
