# Batch 12: does a heritable gossip-refusal gene spread? PRE-REGISTRATION (written from 23:53:42 PIT clock;
freeze time = the git commit that adds designs/b12_gossip_gene.sha256)

Standing OK; follows paper 7 and batch 11 (exploratory: with genomes fixed, a planted gossip-refusal rule does not
pay). Here the rule is a heritable gene under selection, starting from the evolved populations.

## Simulator
e4i_sim.py = e4h_sim.py (frozen in batch 7) + GR_GENE (one extra genome column gr; refusal + max(0, gr) when the
gossip input is negative; gr mutates with the other genes, SD 0.08), GR_INERT (gene carried and mutating but without
effect: the drift baseline) and INIT_GLOB (start each tag from that tag's generation-300 genomes). Founders: gr = 0.2 in
a random 10% of agents, 0 otherwise. Verified before freezing: with the gene off, every pre-existing column equals
e4h_sim.py; the config records GR_GENE, GR_INERT and INIT_GLOB; the active and inert arms give different logs on a
3-generation smoke run.

## Arms (100 generations from the evolved populations; clean complete gossip K 8, σ 0)
| World | Source populations | Arms | Host |
|---|---|---|---|
| GC: persistent partners, link intact | batch 4 GC, tags _b4g00.._b4g59 (60) | GCg (gene active), GCfixg (gene active, gossip about a fixed wrong agent, MODE 3), GCinert | PIT (amd-3) |
| RG: random partners, link cut | batch 9 RG, tags _b9g00.._b9g99 (100) | RGg, RGfixg, RGinert | msi (intel-1) |
Each world is pinned to one host. 18 + 30 jobs of 10 tags.

## Predictions (frozen; scorer b12_score.py). Readout gr_late = mean over generations 80-99 of the population mean of
max(0, gr). Paired bootstrap over tags, B 10000, seed 12345; HIT = registered direction with the CI excluding 0.
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | GCg − GCfixg > 0 | with persistent partners, the gene spreads more when gossip is informative | 0.25 |
| **P-2 (primary)** | GCg − GCinert < 0 | with persistent partners, an active gossip-refusal gene is selected against relative to drift | 0.5 |
| P-3 | RGg − RGinert < 0 | with random partners (link cut), it is selected against | 0.85 |
| P-4 | RGg − RGfixg > 0 | with random partners, informative gossip helps the gene | 0.15 |
No undefined state is registered (gr_mean is defined every generation); anything missing stops the scorer.
