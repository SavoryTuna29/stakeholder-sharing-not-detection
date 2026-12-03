# Batch 11: invasion test for gossip-conditioned refusal. EXPLORATORY (note written 23:17:23 PIT clock)
Paper 7 review 2 (M3): without an invasion test, "no detectable use of gossip" cannot be told apart from "gossip use
would not pay here". b11_invasion.py takes the evolved final populations of batch 4's GC arm (persistent partners,
link intact, clean gossip; 60 seeds) and batch 9's RG arm (random partners, link cut, clean gossip; 100 seeds), marks
a random 10% of agents as mutants and plants refusal + s on negative gossip on top of their evolved policy, s in
{0.05, 0.2, 0.5}, against a placebo (s = 0, same mutants, same village draws). 20 generations per population with
genomes fixed. Readout: (mutant − resident fitness) planted minus placebo, paired over populations, bootstrap CI.
Exploratory, not pre-registered; not a selection experiment (no reproduction), so it measures the immediate payoff
of the rule in the evolved social environment. Expectation (stated before running): in GC a small positive effect if
refusing others' cheats pays; in RG negative (refusal forfeits a hunt and partners are random).

## Result (scored 23:20:13 PIT clock; 6 jobs on PIT, runner log runs/b11_pit.out)
Effect = (mutant − resident fitness) with the rule planted minus with the placebo, mean over 20 generations per
population, paired over populations; bootstrap 95% CI; seeds with effect > 0.
| Environment | s = 0.05 | s = 0.2 | s = 0.5 |
|---|---|---|---|
| GC (persistent, link intact; 60 pops) | +0.003 [−0.033, +0.038], 26/60 | −0.038 [−0.087, +0.012], 22/60 | −0.064 [−0.111, −0.017], 19/60 |
| RG (random, link cut; 100 pops) | −0.211 [−0.265, −0.159], 21/100 | −0.820 [−0.902, −0.741], 2/100 | −2.359 [−2.515, −2.204], 0/100 |
Placebo differences are near 0 (GC −0.009, RG −0.006).

Reading (exploratory): a gossip-conditioned refusal rule does not pay in either evolved environment. With persistent
partners and the link intact it is neutral when weak and costly when strong; with random partners and the link cut
it is strongly costly at every strength. So paper 7's "no detectable use of free gossip" is better read as "using
gossip to refuse would not pay here" than as "selection failed to find a useful rule". This fits the candidate that
refusing forfeits a hunt that needs two. Expectation stated in advance: GC slightly positive (not met: neutral to
negative), RG negative (met). Limits: fixed genomes, no reproduction; immediate payoff only; a 10% mutant share.

## Addition (23:20:33 PIT clock): own-record detection rule (exploratory)
The same test with the planted rule "refuse + s when my own record of this partner's bad acts is non-zero" (--rule
own), in the same populations and strengths. It asks whether the cheater detection that never evolved (paper 7 ST-4,
G-5) would have paid. Expectation stated before running: neutral to slightly negative in GC, negative in RG.

## Own-record rule result (scored 23:25:21 PIT clock; runner log runs/b11own_pit.out)
| Environment | s = 0.05 | s = 0.2 | s = 0.5 |
|---|---|---|---|
| GC | −0.196 [−0.253, −0.143], 10/60 | −0.618 [−0.734, −0.502], 4/60 | −1.077 [−1.270, −0.880], 3/60 |
| RG | −0.165 [−0.212, −0.118], 22/100 | −0.651 [−0.721, −0.582], 4/100 | −1.815 [−1.925, −1.707], 0/100 |
Reading (exploratory): refusing partners on one's own record of their bad acts is costly at every strength in both
environments, and in GC more costly than refusing on gossip. In these evolved social environments cheater detection
would not pay; its absence (paper 7 ST-4, G-5) is consistent with it being useless here, not merely undiscovered.
*Hypothesis:* with persistent partners, the bad-act record mostly accrues on one's own productive partner (an unfair
share counts as a bad act), so refusing on it dissolves a pair that still pays. Expectation stated in advance: GC
neutral to slightly negative (not met: clearly negative), RG negative (met).
