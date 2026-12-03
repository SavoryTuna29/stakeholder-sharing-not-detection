# Batch 15: a world where catching cheats pays. Stage A: CALIBRATION (EXPLORATORY; note written 2026-12-03 02:15:54 PIT clock)

Lead's queue item 1 (top priority). Paper 7 and batches 11–14: in the evolved villages, refusing on gossip or on
one's own record does not pay, and a detection gene is not favoured. Here we build a world where it should pay,
check by an invasion test that it would, and only then pre-register the from-scratch test (Stage B).

## Simulator: e4l_sim.py = e4k_sim.py (frozen in batch 14) + fixed parasites
- PARA_N parasite agents are added to the village every generation. They do not evolve or reproduce. They have
  identities and records like anyone else, so own records and gossip about them carry information.
- Parasite outputs are fixed: never refuse, always signal "trustworthy", invest PARA_SEND, return PARA_RET 0 as
  carrier, always try to steal (up to PARA_STEAL; residents can steal up to STEAL_MAX 0.5), never give.
- **Resident-only readouts:**
  - ref_para / ref_res: refusal of a parasite / resident partner;
  - the same where the resident has no own record of the partner as an offender (\_nk, what gossip and signals
    add);
  - para_gap and para_gap_nk (parasite minus resident refusal);
  - fit_res.
- **Verified:** with PARA_N 0, every pre-existing log column and the test files equal e4k (2 tags, 30
  generations).

## Calibration grid (msi; runs/b15cal_queue_msi.json; 16 jobs)
- Settings: PARA_N {10, 20} (with 50 residents) × PARA_STEAL {0.5, 2.0} × PARA_SEND {0, 0.6}.
- Fixed: persistent partners, partner choice, clean gossip (K 8, σ 0).
- 10 populations per setting (tags _c0.._c9), 300 generations from random genomes.
- **Then:** the invasion test b15_invasion.py (batch 11's method with parasites present) on the generation-300
  residents. 10% mutants get refusal + s (0.05, 0.2) when the own record is non-zero (own rule) or the gossip input
  is negative (gossip rule), against a placebo; 20 generations.
- **Selection criterion for Stage B, stated before any calibration run:** settings where the own-rule invasion
  effect at s 0.2 has a 95% CI above 0. Among those, prefer the mildest setting (fewest parasites, then lowest
  theft). If none qualifies, the grid is extended (more parasites or theft), not the criterion.
- The calibration evolution logs will also show whether detection evolved (para_gap). That is disclosed, and
  Stage B uses fresh seeds.

## Stage A result (exploratory; scored 2026-12-03 02:46:10 PIT clock)
Calibration invasion tests (runs/b15inv_msi.out; 10 populations per setting, 20 generations):
- **No setting gives a meaningful positive own-rule invasion.**
  - Cooperative settings (parasites invest 0.6; resident fitness about 0.88): the own rule is costly or null
    (p10s05d06 −0.276 [−0.642, +0.000] at s 0.2; p20s05d06 −0.020). The gossip rule is weakly positive only at
    p20s05d06 (+0.082 [−0.001, +0.195]).
  - Free-rider settings (parasites invest 0) and heavy-theft settings: cooperation never boots up (resident
    fitness about 0.28; residents refuse about 90% of encounters), and every effect is ≤ 0.003 in size.
    Two pass "CI > 0" only at the third decimal: p10s20d06 +0.002 [+0.000, +0.005] and p20s20d00 +0.001
    [+0.000, +0.003]. These are not counted as a world where catching cheats pays.
- **Calibration evolution end states (gens 250–299):** parasite − resident refusal gap 0.02 to 0.08 in the
  cooperative settings (p20s05d06 +0.083), about 0 elsewhere.
- **Reading:** parasites that invest are still useful hunting partners (when the resident carries); parasites that
  don't invest stop cooperation from booting up at all.

## Stage A2: extension (added 02:46:11, before running; criterion unchanged)
- Free-riding, thieving parasites (PARA_SEND 0) are put into ESTABLISHED cooperative villages: residents start from
  batch 4's evolved GC populations (_b4g00.._b4g09, generation 300; INIT_GLOB on msi as batch 13). This replaces
  "from scratch", where such parasites prevent cooperation.
- Grid: PARA_N {5, 10} × PARA_STEAL {0.5, 1.0}; 100 generations with parasites (runs/b15calA2_queue_msi.json).
- Invasion tests (own and gossip rules, s 0.05 / 0.2) on the generation-0 genomes (parasites just arrived) and on
  the generation-100 residents.
- Same selection criterion: own rule, s 0.2, CI > 0, mildest qualifying setting. A trivially small effect
  (< 0.01) does not count, as in Stage A.
- **Deviation (03:03:37):** PARA_N 5 is impossible: 55 agents are not divisible by the group size 10, and
  both p5 jobs failed at the size assert. The p5 settings are replaced by PARA_N 20 (A2p20s05, A2p20s10;
  runs/b15calA2b_queue_msi.json), before any A2 readout was looked at.

## Stage A2 result (exploratory; 2026-12-03 03:09:44 PIT clock; runs/b15invA2_msi.out)

**Selection criterion: NOT MET in any setting.**
- Own-rule invasion at s 0.2 is strongly negative everywhere:
  - generation 0: −0.58 to −0.72;
  - generation 100: −0.72 to −0.82;
  - 0–1 of 10 positive in every cell.
- The gossip rule is about null: 15 of 16 cells have CIs spanning 0. The one exception, A2p10s05 at generation 0
  with s 0.2 (+0.100 [+0.003, +0.208]), is not taken as evidence among 16 tests.

**But discrimination against parasites EVOLVES** (generations 0–9 → 90–99, 10 populations each):
| Setting | para_gap | para_gap_nk (no own record) | fit_res |
|---|---|---|---|
| A2p10s05 | 0.083 → 0.146 | 0.102 → 0.149 | 2.17 → 2.55 |
| A2p10s10 | 0.088 → 0.175 | 0.096 → 0.190 | 2.18 → 2.52 |
| A2p20s05 | 0.069 → 0.163 | 0.078 → 0.152 | 2.00 → 2.21 |
| A2p20s10 | 0.083 → 0.186 | 0.092 → 0.165 | 1.83 → 2.41 |

**Reading.**
- Blanket refusal on any own bad-act record is costly, because the record also flags productive residents (unfair
  shares).
- The evolving networks nevertheless learn to refuse parasites specifically, and they do it as much when they have
  no own record of the partner. Candidate cues are gossip (rep), the absence of good acts (gp), and the encounter
  count (ni).
- The planted rules were the wrong proxy for "detection would pay". Stage B needs the lead's decision (asked
  03:09:44), not a moved criterion.
