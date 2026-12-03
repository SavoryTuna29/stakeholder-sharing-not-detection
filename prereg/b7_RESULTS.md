# Batch 7 results: partner-fixed shuffled gossip (scored 21:18 PIT clock, 2026-12-02)

Frozen at 02b5209 (commit 21:05:37); all 6 hashes re-checked OK. 18 jobs on PIT (amd-3), 21:05:48-21:16:07, 0
failures. Scorer: `python b7_score.py` unchanged -> runs/b7_score.json.

| ID | Contrast | Result [95% CI], n, seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **F-1 (primary)** | rep_gap GC − GCfix > 0 | −0.0002 [−0.0140, +0.0132], 60, 29 | 0.2 | miss |
| F-2 | returned share GC − GCfix > 0 | +0.012 [−0.022, +0.051], 56, 29 | 0.25 | miss |
| F-3 | rep_gap GC − GN > 0 | +0.010 [−0.003, +0.023], 60, 33 | 0.3 | miss |
| X (exploratory) | refusal GCfix − GC | +0.005 [−0.082, +0.091] | — | — |
| X (exploratory) | theft attempts GCfix − GC | −0.043 [−0.086, −0.004] | — | — |

Undefined (registered state): ret in 10 runs (collapsed villages: GC 2, GCfix 2, GN 6); none for rep, dgf, disc.

## Reading
- **F-1 MISS replicates paper 7's headline with the reviewer's better control.** Against a control whose input is as
  stable as true gossip but carries no information about the partner, clean gossip still produces no extra refusal
  of partners others know to be cheats (−0.0002). F-3 replicates batch 4's G-2 (gossip on vs off) as a null on
  fresh seeds.
- **Batch 4's post-hoc theft effect does not replicate.** Post hoc, on these fresh seeds: theft GC − GN −0.016
  [−0.092, +0.058], refusal GC − GN −0.019 [−0.126, +0.084] (batch 4: theft GC − GN +0.050 [0.007, 0.101]). Paper 7's
  "gossip acts as a noisy drive on theft" hypothesis should be reported as not replicated.
- Sharing with gossip on vs off again shows no difference (GC − GN −0.004 [−0.044, +0.040], post hoc).
