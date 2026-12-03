# Batch 18 results (scored 2026-12-03 04:49:30 PIT clock): parasite discrimination evolves, weakly; gossip does not help

**Read first.**
- Batch 15's planted-rule invasion criterion FAILED: a planted own-record refusal rule is costly everywhere,
  because the own bad-act record also flags productive residents.
- This batch is detection EVOLVING in ESTABLISHED cooperative villages (batch 4 GC populations), not from
  scratch.

## Gates
- **Hashes:** all OK.
- **Runs:** 400 of 400; one code version (crc 2038834550, msi).
- **Manipulation gate:** PASSED (0 identical pairs on every registered contrast; all fields right).
- **Undefined units:** none.

## Confirmatory (50 source populations × 2 salts; paired bootstrap over source populations)
| ID | Contrast | Mean [95% CI] | pos | Verdict |
|---|---|---|---|---|
| **P-1** | rise: Bon − Bfrz > 0 (evolution beyond village state) | +0.014 [+0.003, +0.027] | 33/50 | **HIT** |
| **P-2** | nk_late: Bon − Bfix > 0 (gossip helps without own record) | +0.015 [−0.002, +0.036] | 25/50 | miss |
| P-3 | nk_late: Bon − Boff > 0 | +0.008 [−0.008, +0.025] | 26/50 | miss |
| P-4 | rise(Bon) > 0 | +0.014 [+0.004, +0.025] | 34/50 | HIT |

Cells (para_gap = refusal of parasites − of residents):
| | Bon | Bfix | Boff | Bfrz |
|---|---|---|---|---|
| early (gen 0–9) | 0.034 | 0.027 | 0.029 | 0.028 |
| late (gen 90–99) | 0.048 | 0.031 | 0.041 | 0.028 |
| rise | 0.014 | 0.004 | 0.012 | 0.000 |
| nk_late | 0.043 | 0.028 | 0.035 | 0.023 |

## Secondary: cue analysis (registered method; Bon, salt u1, 50 populations)
- **Policy-level gap** (REF probability, parasites − residents): 0.030 [0.005, 0.062] at generation 0 →
  0.047 [0.012, 0.089] at generation 100.
- **Permutation importance at generation 100:**
  - sig 0.029 [−0.002, +0.066];
  - ni 0.019 [0.000, +0.041];
  - energy 0.010;
  - gn 0.001 (change +0.008 [+0.001, +0.015], the only CI-excluding change);
  - rep 0.001 [−0.000, +0.002];
  - gp −0.000.
- **Gossip (rep) carries essentially none of the discrimination.** It rests mostly on the partner's signal and the
  encounter count. Parasites always signal "trustworthy", so evolved residents treat that signal with suspicion.
  The own bad-act record (gn) gains a little weight over the 100 generations.

## Reading
- With free-riding thieves in an established cooperative village, discrimination against them does evolve (P-1,
  P-4).
- But it is small here: +0.014 in refusal gap over 100 generations, against +0.09 in exploratory A2 on other
  source populations (_b4g00..09). The size depends strongly on the population.
- Gossip does not help (P-2, P-3; the cue analysis gives rep near-zero weight), which matches paper 7's
  "no detectable use of gossip".
- The cues used are the partner's signal and how often one has met it, not the reputation channel.
