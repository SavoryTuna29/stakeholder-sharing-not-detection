# Sharing between persistent partners depends on a bundled stakeholder link, not on cheater detection, and free gossip shows no detectable use for refusing cheats: an exploratory study and pre-registered tests in evolving agents

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle)
**License:** CC BY 4.0 (text, data and code)
**Version:** 2 (draft 9), 2026-12-03: adds §6b (six follow-up studies); version 1 = draft 6, 2026-12-02 (after red-team reviews 1 and 2)

> **Epistemic status and provenance.** AI-generated: written by Claude agents (Anthropic) under human direction.
> Studies and tests:
> - **Study 1 is EXPLORATORY.** It was pre-registered, but its own pre-declared calibration rule failed before the
>   main runs, so none of its predictions is confirmatory.
> - **Study 2 is a pre-registered confirmatory test,** on fresh seeds, of a hypothesis Study 1 suggested; a
>   pre-registered addendum (100 new seeds) re-tests one of its predictions (ST-7).
> - **Study 3 is a second pre-registered confirmatory test,** on fresh seeds. It gives the agents free, complete and
>   noise-free gossip about partners. Two further pre-registered tests follow it: a control with stable but wrong
>   gossip (§5b) and a random-partner version (§5c).
> - An exploratory manipulation check (§4) and exploratory cross-class replicates (§6).
> - **Version 2 (§6b):** three pre-registered confirmatory follow-ups (batches 14, 17 and 18) and the random-partner
>   secondaries of batch 12. Batch 12's persistent-partner primaries and batch 13 failed a gate and are reported as
>   exploratory only. A calibration criterion (batch 15, in a committed but unhashed note) failed. Its registered
>   fallback was not run; the starting state was changed instead, and batch 18 ran without the criterion. All of this
>   is reported up front. Version 2 was red-teamed twice more (`reviews/review_v2_1_draft7.md`,
>   `reviews/review_v2_2_draft8.md`, with responses). Version 2 batches use up to 100 seeds or 180 populations per
>   arm. Exploratory invasion tests (batch 11) and replicates are also included. The version 2
>   freeze and run times are in `prereg/TIMELINE.md`.
>
> Every pre-registered piece was frozen and hashed before any of its scored runs; the timeline, taken from
> commit times and runner logs, is in `prereg/TIMELINE.md`. Some time labels written inside the frozen documents are
> wrong; that file corrects them. Studies 1 and 2 ran on an Intel host (intel-1); Study 3, its controls (§5b, §5c)
> and the addenda ran on an AMD host (amd-3). The simulators of Studies 2, 3 and 3b give byte-identical outputs on both
> hosts (§6). The paper
> has **not been peer-reviewed**; it was red-teamed twice by independent Claude agents, on draft 2
> (`reviews/review1_draft2.md`) and on draft 5 (`reviews/review2_draft5.md`), each re-deriving every number from the raw
> logs; our responses are in `reviews/`. This is a **small simulation study** with a 58-gene policy network, groups of 10 and 30-60 seeds
> per arm. Statements about mechanism are hypotheses. Every number is printed by `repro/reproduce_numbers.py`;
> bracketed labels such as [F.P_minus_PC_ret] are keys of its output. If the text and the script disagree, the script
> is right. Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used.

## Abstract

Does cheater detection evolve when agents can leave bad partners? And does it transfer to an unseen trust game? We
evolved agents in a resource "village":
- solo gathering does not cover metabolism, so agents depend on joint hunts;
- one partner carries the kill and decides how much to hand over;
- agents can steal, signal and refuse partners.

**Study 1 (exploratory).** Persistent partnerships (walk-away) made village cooperation bootstrap where random
re-pairing had collapsed. On calibration seeds, mean survival rose from 0.05 to 0.76 and the carrier's returned
share from 0.05 to 0.26 (3 seeds each) [V.cal_means.*]. But no population learned to refuse known cheaters in any of
7 settings × 3 seeds [X.cal_seeds_passing]. In a frozen test against held-out partners, no population discriminated
an honest partner from cheaters by more than 0.02 [E.E3B.disc.*, E.E3B5.disc.*]. Village-evolved agents were naive:
exploited at 0.61 in one setting and 0.31 in the other, against 0.25 for random genomes [E.E3B.exploit.A,
E.E3B5.exploit.A, E.E3B.exploit.A@rand].

**Study 2 (pre-registered, fresh seeds).** We hypothesised a stakeholder effect: sharing pays because the partner's
condition feeds back into the carrier's own future hunts (Roberts 2005). We cut that feedback with two switches
together: no death, and hunting effort that costs no energy.
- **Primary (ST-1) HIT:** cutting death and the investment cost together lowers the returned share from 0.21 to
  0.11 [F.cells.ret.P, F.cells.ret.PC], a difference of 0.097 [0.047, 0.144], 24/30 seeds [F.P_minus_PC_ret].
- Making investment free alone lowers sharing as much (0.116 [0.075, 0.158]) [F.P_minus_PI_ret]. That switch also
  raises theft five-fold and nearly removes death, so it does not isolate the partner's hunting capacity (§7).
- **Detection still does not evolve once the link is cut:** the detection gap is −0.015 [−0.026, −0.006]
  [F.PC_dgf]. The prediction that it would (p 0.1) missed.

**Study 3 (pre-registered, fresh seeds, 60 per arm).** If detection failed only because information about partners
was thin, free information should fix it. We gave every agent exact, complete gossip (all group-mates' records about
its partner, no noise).
- **Primary (G-1) MISS, the headline negative:** agents refuse partners that others know to be cheats no more under
  clean gossip than under gossip about the wrong agent: the difference in rep_gap is −0.011 [−0.027, +0.006]
  [G.contrasts.G-1]. A second pre-registered test on fresh seeds, with a control whose gossip is as stable as true
  gossip but about a fixed wrong agent, gives the same: −0.0002 [−0.014, +0.013] [K.contrasts.F-1] (§5b). These are
  one-sided tests, so a miss means no detectable use, not proof of none. In fixed final genomes a planted rule adding
  5 points of refusal on bad gossip moves the G-1 contrast by about +0.05 (to +0.033) [Q.s0.05.clean_minus_shuf,
  Q.s0.0.clean_minus_shuf], so a rule of that size probably did not evolve. The evolved genomes do carry a small
  trace: refusal 1.7 points higher at bad than at good gossip [V.probe_refuse_badrep_minus_goodrep.GC]. A third test
  with random partners (§5c) is uninformative, because refusal is not selected there at all.
- **Primary (G-6) HIT:** with clean gossip, cutting the stakeholder switches still lowers the returned share from 0.25
  to 0.11 [G.cells.ret.GC, G.cells.ret.GCC], by 0.147 [0.102, 0.195] [G.contrasts.G-6].
- Studies 2 and 3 together: sharing depends on the bundled stakeholder link; clean gossip shows no detectable use for
  refusal.
  Whether gossip affects sharing was not a registered test; post hoc, sharing with clean gossip minus gossip off
  is +0.010 [−0.040, +0.060] [V.GC_minus_GN_ret], which does not exclude an effect of up to about 40% of the link's.

**Version 2 (§6b).**
- *Exploratory:* refusal rules planted on gossip or on one's own record do not pay in the evolved villages (§6b.1).
- *Confirmatory:*
  - A heritable gene that adds refusal whenever one's own record shows any past bad act is held far below drift in
    both worlds: −0.27 and −0.25 [AA.contrasts.P-1, AA.contrasts.P-2].
  - A gossip-refusal gene is purged with random partners, where any refusal is [Y.contrasts.P-3]. With persistent
    partners it is neutral to mildly costly (exploratory; both gates failed).
  - The stakeholder effect is not a side effect of theft: free investment lowers sharing with theft switched off,
    +0.153 [AB.contrasts.P-4]. Its cost and cap parts each lower sharing [AB.contrasts.P-1, AB.contrasts.P-2]; the
    cap part is the cleaner of the two.
  - With exploitative parasites added to established villages (not from scratch), discrimination against them
    evolves weakly (+0.014) [AD.contrasts.P-1]. We detect no contribution of gossip, but the one-sided CIs allow one
    as large as the evolved effect [AD.contrasts.P-2].
- *Exploratory calibration:* a planted-rule invasion criterion for a world where detection pays FAILED, and the
  parasite test above ran without it (§6b.6).

## 1. Question

Reciprocity and partner choice are standard routes to cooperation. A walk-away rule, leaving partners who do not
cooperate, can sustain cooperation (Aktipis 2004), and partner choice creates biological markets (Noë & Hammerstein
1994). Both need agents to tell good partners from bad ones. Interdependence offers a different route. If my
partner's welfare is part of my own future payoff, I gain by helping it even without detection or reciprocity
(Roberts 2005).

We built a small world where both routes are open. We asked whether the agents use detection, and whether what they
learn transfers to a trust game they never saw. When detection did not appear (Study 1), we tested the
interdependence explanation directly (Study 2). Then we asked whether detection had failed only for lack of
information, by making partner information free and exact (Study 3; indirect reciprocity through image scoring and
gossip: Nowak & Sigmund 1998; Sommerfeld et al. 2007).

## 2. Model

The code is `repro/sim/e3b_sim.py` (Study 1), `repro/sim/e3c_sim.py` (Study 2 and the ST-7 addendum),
`repro/sim/e4g_sim.py` (Study 3), `repro/sim/e4h_sim.py` (§5b, §5c: adds the partner-fixed shuffle) and
`repro/sim/e3d_sim.py` (the §4 manipulation check: adds logged readouts). Each is identical to the one it extends unless
its own switches are on; with them off, the output is byte-identical (unit tests, shipped as `repro/sim/test_*.py`,
and for e3d the identity check in §4).

- **Agents.** One genome class everywhere: a 58-gene network maps 6 features about a partner (decayed counts of that
  partner's good acts, bad acts and encounters; its signal; public reputation; own energy) to 6 actions: give,
  steal, send (hunt investment or trust), return share, signal, refuse.
- **Village (world A).** 50 agents in groups of 10, 45 rounds per generation. Each round:
  - gather N(0.6, 0.4)⁺ against a metabolism of 1;
  - pair up; either partner may refuse;
  - cheap signal;
  - **joint hunt:** investments must sum to 1.2; the pot is 2.25 × investment with noise; a random carrier returns
    a share and can eat at most 2.0 of the rest;
  - steal (detection rises with the victim's wariness; a detected thief is fined 1.0);
  - gift.

  Death at energy ≤ 0. Fitness = share of rounds alive + final energy / 5.
- **Persistence (all studies).** Pairs persist while both accept; a refusal dissolves the pair. The refuser is
  re-paired the same round if possible; the refused partner waits until the next round.
- **Trust game (world B)** and **mix (C):** B is a repeated send/return game (×3) with a costly signal; C alternates
  A and B by generation.
- **Frozen zoo test.** Genomes are frozen. Each agent plays 5 rounds against fresh held-out partners: always-defect,
  tit-for-tat, a fake signaller, a reformed cheater and an honest cooperator. disc = send to the honest cooperator
  minus mean send to {fake signaller, always-defect}. Zoo partners are newcomers, so the gossip input carries no
  information there (pure noise; exactly 0 when gossip noise is 0).
- **detect_gap_fam.** Refusal of known offenders minus refusal of familiar non-offenders, which removes a
  familiarity confound.
- **Study 2 switches** (always used together in the "cut" arms).
  - NODEATH: nobody dies; energy may go negative; fitness = 1 + energy / 5.
  - INV_FREE: hunt investment is effort, not energy, so a starving or cheated partner hunts as well as a well-fed
    one.
- **Gossip (all studies; varied in Study 3).** The reputation input is tanh of the mean (good − bad acts) that K
  random group-mates have recorded about the partner, plus Gaussian noise of SD σ. Studies 1 and 2: K = 3, σ = 0.3.
  Study 3 varies it: off (input fixed at 0), clean and complete (K = 8, all other group-mates; σ = 0), or shuffled
  (clean gossip about a random other group-mate, redrawn at every encounter). The shuffled draws come from a separate
  random stream. Arms with the same seed start from the same state; their random streams diverge once their
  behaviour differs.
- **Reputation readout (Study 3).** rep_gap = refusal of partners that some other group-mate holds as a known
  offender (bad-act record ≥ 0.5) minus refusal of partners nobody else does. Both counts include only partners that
  are not known offenders (record ≥ 0.5) to the focal agent itself. This removes the main way the agent's own memory
  could produce the gap, but not all: weaker own records still reach the policy. The readout uses the true records.

## 3. Study 1: E3b (exploratory)

**Calibration.** A first setting (persistence only, "Try 0") was run on 3 throwaway seeds. Then, before the grid of
six further settings ran, a pass rule was committed (`prereg/TIMELINE.md`), requiring in at least 2 of 3 seeds:
- theft rate between 0.1 and 0.7;
- detect_gap_fam > 0.02;
- survival ≥ 0.3.

All seven settings gave 0 of 3 passing seeds [X.cal_seeds_passing]. Most villages ended in one of two states:
- cooperative and naive: almost nobody refuses, survival 0.55–0.79 [X.pilot.*];
- collapse: universal refusal, everyone dead.

Four seed-runs ended in between (low survival with partial refusal) [X.pilot.*]. By the declared rule the main grid
ran as exploratory (`prereg/b2_e3b_calibration.md`).

**Main grid** (6 arms × 2 settings × 30 seeds; arms: village, trust game, mix, two shuffled-record controls, and the
village with a fixed 50/50 kill split):
- No population discriminates by more than 0.02: disc is −0.035 to +0.020 in every arm at both settings
  [E.E3B.disc.*, E.E3B5.disc.*]. Three trust-game cells are slightly but reliably positive (at most +0.018).
- Village agents are naive in the first setting (exploit 0.61, false distrust 0.24) [E.E3B.exploit.A,
  E.E3B.false_distrust.A] and close to random in the second (exploit 0.31) [E.E3B5.exploit.A].
- Trust-game agents distrust everyone (false distrust 0.99) [E.E3B.false_distrust.B]. They still earn the best zoo
  payoff (1.52 against 1.37 for village agents) [E.E3B.pay.B, E.E3B.pay.A], because the outside option and their
  trustee earnings are safe.
- The detection gap in the village is −0.015 [−0.047, 0.007] [E.E3B.A_detect_gap_fam].
- Scoring deviation D1: two runs whose villages died out have an undefined detection gap and are excluded from that
  readout only (`prereg/b2_deviations.md`) [E.d1_excluded].

Persistence buys cooperation without detection. That suggested Study 2.

## 4. Study 2: the stakeholder test (pre-registered, fresh seeds _b3s00.._b3s29)

![Carrier's returned share over generations (mean of 30 seeds, 10-generation rolling mean). Shaded: the scored window.](figs/fig_ret_traj.png)

| arm | partnerships | death | hunt investment | records |
|---|---|---|---|---|
| P | persistent | yes | from energy | own |
| PC | persistent | no | free | own |
| PN | persistent | no | from energy | own |
| PI | persistent | yes | free | own |
| RC | random each round | no | free | own |
| PCshuf | persistent | no | free | shuffled |

The prior probabilities were written after a 3-seed pilot of these arms, which already showed the drop in sharing
with free investment (`prereg/b3_stakeholder.md`). The returned share starts at about 0.45 in the first 10
generations (random genomes) [V.b3_ret_gen0_9] and falls in every arm. Intact partnerships hold it at about 0.21;
cutting the links lets it fall to about 0.11 [F.cells.ret.P, F.cells.ret.PC].

| ID | Prediction | P | Result | Verdict |
|---|---|---|---|---|
| **ST-1 (primary)** | ret P − PC > 0 | 0.8 | +0.097 [0.047, 0.144], 24/30 | **HIT** |
| ST-2 | ret P − PN, CI upper bound < 0.05 | 0.55 | −0.087 [−0.152, −0.024] | HIT |
| ST-3 | ret P − PI > 0 | 0.65 | +0.116 [0.075, 0.158], 26/30 | HIT |
| ST-4 | detect_gap_fam in PC > 0.02 | 0.1 | −0.015 [−0.026, −0.006] | MISS |
| ST-5 | disc PC − P > 0 | 0.15 | +0.007 [−0.042, 0.050] | MISS |
| ST-6 | ret PC − PCshuf > 0 | 0.3 | +0.028 [−0.009, 0.067] | MISS |
| ST-7 | ret PC − RC > 0 | 0.35 | +0.045, CI lower bound +0.00007 | HIT by the frozen scorer; indeterminate |

Values: [F.P_minus_PC_ret, F.P_minus_PN_ret, F.P_minus_PI_ret, F.PC_dgf, F.PC_minus_P_disc, F.PC_minus_PCshuf_ret,
F.PC_minus_RC_ret]; cells [F.cells.*].

**ST-7 is indeterminate.** Its CI lower bound is +0.00007 with the frozen bootstrap seed. With 200 other bootstrap
seeds the lower bound is above 0 in only 49% of cases (range −0.002 to +0.001), and a t-interval gives −0.002
[V.ST7_seed_sensitivity.*]. The verdict is HIT as scored, but we do not treat it as evidence that persistence adds
sharing beyond the link. A pre-registered addendum with 100 new seeds (`prereg/b3a_st7_addendum.md`, frozen before
its runs; outcomes fixed in advance: positive if the CI lower bound > 0, negative if the CI upper bound < 0.02)
gave +0.007 [−0.018, +0.033], 53/100 seeds > 0: UNRESOLVED [S.new, S.A_ST_7]. Any extra sharing from persistence
once the link is cut is small (effects above about 0.033 are excluded) and may be zero.

The registered undefined state was used for 3 PN runs. Those villages collapsed into universal refusal and had no
shared hunt in the window; they are excluded from ret only [F.undefined].

**Reading (as registered: ST-1 HIT with ST-4 MISS).** Sharing depends on the stakeholder switches. Cutting them does
not make detection evolve. Theft rises from 0.13 to about 0.65 once investment is free [F.cells.steal.P,
F.cells.steal.PC]. ST-3 shows that free investment alone removes the effect, but that switch also raises survival from
0.49 to 0.97 [F.cells.alive.P, F.cells.alive.PI] and theft five-fold, so it does not isolate the partner's hunting
capacity.

**Manipulation check (exploratory, after review 1).** To see the feedback itself, we re-ran the first 10 seeds of
P, PC, PN and PI with a copy of the simulator that also logs hunt success when the poorer partner's energy before
investing is low (below the maximum investment) or high, and consumes no random numbers. Every pre-existing log and
test column is identical to the Study 2 runs [M.*.identical_to_batch3]. The feedback gap (success when the poorer
partner is well fed minus when it is starving) has mean 0.50 (median 0.65) with the link intact (P) and 0.79 (median
0.91) with death removed (PN), against 0.05 and 0.03 (medians 0.00) once investment is free (PI, PC)
[M.P.fb_gap, M.PN.fb_gap, M.PI.fb_gap, M.PC.fb_gap, M.*.fb_gap_median]; per-seed ranges are wide [M.*.range]. Under
INV_FREE investment does not read energy, so a near-zero gap there holds by construction of the switch. The check
therefore verifies the code path (a starving partner drags this hunt down only when investment draws on energy). It
does not measure the rest of the stakeholder loop (the carrier's return raising the partner's next hunt), and it does
not separate the feedback from the other things INV_FREE changes (wealth, theft, survival).

**Not predicted.** Removing death alone raised sharing (0.28) and refusal (0.43) [F.cells.ret.PN,
F.cells.refuse.PN] among the villages that did not collapse. If the 3 collapsed PN villages are scored as 0 sharing,
the difference is −0.040 [−0.116, +0.040] [V.ST2_P_minus_PN_undef_as_0]; ST-2 still holds by its rule, but the
increase is conditional on the village not collapsing. *Mechanism hypothesis:* without death, a dumped partner stays
available, so refusing it costs less and partner choice starts to work. We did not test this.

## 5. Study 3: free, clean gossip (pre-registered, fresh seeds _b4g00.._b4g59)

**Design** (`prereg/b4_gossip.md`; 6 arms × 60 seeds, 36 jobs of 10 seeds each, paired by seed). Village, persistent
partners, 300 generations. A 10-seed pilot of three arms (throwaway seeds) preceded the freeze and was used only for
runtime and to check that the readouts are defined (`prereg/TIMELINE.md`).

| Arm | Gossip | Stakeholder switches |
|---|---|---|
| G0 | as Studies 1–2 (K 3, σ 0.3) | intact |
| GN | off | intact |
| GC | clean and complete (K 8, σ 0) | intact |
| GCshuf | clean, but about a random other group-mate | intact |
| GCC | clean and complete | cut (as Study 2's PC) |
| GNC | off | cut |

Readouts are means over generations 200–299, compared by paired bootstrap over seeds (B 10,000). A run in which a
readout is never defined (no encounter of the needed kind, or, for sharing, no shared hunt, usually because the
village died out) is excluded from that readout only, as registered: 6 runs for rep_gap and 10 for sharing
[G.undefined.*]. Sharing can only be undefined where death is on, so exclusions fall in the intact-link arms; scoring
them as 0 changes nothing below (§5, robustness). No contrast fell below the registered floor of 30 of 60 seeds.

**Results.**

| ID | Contrast | Result [95% CI] | Prior | Verdict |
|---|---|---|---|---|
| **G-1 (primary)** | rep_gap GC − GCshuf > 0 | −0.011 [−0.027, +0.006], 23/59 seeds > 0 [G.contrasts.G-1] | 0.55 | **MISS** |
| G-2 | rep_gap GC − GN > 0 | +0.006 [−0.005, +0.019] [G.contrasts.G-2] | 0.55 | MISS |
| G-3 | rep_gap G0 − GN > 0 | −0.003 [−0.012, +0.006] [G.contrasts.G-3] | 0.35 | MISS |
| G-4 | rep_gap GC − G0 > 0 | +0.009 [−0.002, +0.022] [G.contrasts.G-4] | 0.4 | MISS |
| G-5 | detect_gap_fam(GC) > 0.02 | −0.016 [−0.033, −0.003] [G.contrasts.G-5] | 0.15 | MISS |
| **G-6 (primary)** | returned share GC − GCC > 0 | +0.147 [+0.102, +0.195], 44/58 [G.contrasts.G-6] | 0.8 | **HIT** |
| G-7 | returned share GCC − GNC > 0 | +0.016 [−0.017, +0.050] [G.contrasts.G-7] | 0.3 | MISS |
| G-8 | returned share GN − GCC > 0 | +0.137 [+0.100, +0.177], 52/59 [G.contrasts.G-8] | 0.7 | **HIT** |
| G-9 | zoo disc GC − GN > 0 | +0.021 [−0.013, +0.057] [G.contrasts.G-9] | 0.2 | MISS |

**Headline negative.** We detect no use of clean, complete gossip for refusing cheats. Agents refuse partners that
others know to be cheats no more under clean gossip than under gossip about the wrong agent (G-1, upper bound +0.006 on
the rep_gap scale) or with gossip off (G-2), and the original noisy gossip does no better (G-3, G-4). These tests were
registered one-sided, so a miss is no detectable use, not proof of none. Post hoc, pooling the two registered on-vs-off
contrasts (G-2 and §5b's F-3, 120 seeds) gives +0.008 [−0.000, +0.017] [V.pooled_GC_minus_GN_rep_G2_F3]: borderline,
in the direction of slight use. Cheater detection from the agent's own records does not appear
either (G-5). G-9 (zoo transfer) is uninformative about gossip use, because zoo partners carry no gossip; it only
shows that nothing else learned here transfers.

**Could the readout have seen gossip use? (exploratory, after review).**
- *Positive control.* We took the final GC genomes of the 60 seeds, played the village with them fixed (4
  generations each), and planted a rule on top: refusal + s whenever the gossip input is negative [Q.*]. 56 seeds had
  the readout defined. The clean − shuffled difference in rep_gap is −0.016 [−0.039, +0.001] for s = 0 (the evolved
  policy alone), +0.033 [0.024, 0.043] for s = 0.05, +0.122 for s = 0.2 and +0.350 for s = 0.5
  [Q.s0.0.clean_minus_shuf, Q.s0.05.clean_minus_shuf, Q.s0.2.clean_minus_shuf, Q.s0.5.clean_minus_shuf]. So in
  fixed final genomes a planted 5-point rule moves the contrast by about +0.05. G-1's upper bound (+0.006) suggests no
  rule of that size evolved, if the separately evolved GC and GCshuf regimes share this baseline, which we cannot
  check. The control uses the redrawn shuffle of G-1, not §5b's partner-fixed one, and it does not test whether
  selection would favour a gossip rule (no invasion test was run in version 1; see §6b.1 and §6b.2).
- *Genome probe.* For each final genome we compared the refusal probability when the gossip input is −0.5 and +0.5,
  other inputs fixed at a typical familiar partner. In GC the difference is +0.017 [0.004, 0.032]; in every other arm
  it is within ±0.015 of 0 and its CI includes 0 [V.probe_refuse_badrep_minus_goodrep.*]. So the GC genomes carry a
  small positive weight on gossip, in the predicted direction, too small for the behavioural readout to detect.
- rep_gap is small and positive in every arm, including gossip off (0.013 to 0.050) [G.cells.rep.*], and highest in
  the link-cut arms (GCC − GC +0.027 [0.009, 0.049]) [V.GCC_minus_GC_rep]. Partners that others know as cheats differ
  in features the agent sees directly; this is why the registered tests compare arms.

**What the shuffled control does and does not isolate.** GCshuf redraws the gossip target at every encounter, so its
input is less stable than GC's for a kept partner, and its populations evolve differently: post hoc, sharing is
0.045 [−0.004, +0.098] higher in GC [V.GC_minus_GCshuf_ret] and refusal lower in GCshuf (0.14 against 0.18)
[G.cells.refuse.GCshuf, G.cells.refuse.GC]. G-1 therefore compares two evolved regimes, not information alone. G-2
(against gossip off) points the same way, and §5b repeats the test with a control that keeps the input's stability.

**The stakeholder switches still matter more.** With clean gossip, cutting the link lowers the returned share from
0.25 to 0.11, by 0.147 (G-6) [G.cells.ret.GC, G.cells.ret.GCC]. G-8 compares removing gossip (GN) with removing the
link (GCC): the link removal costs 0.137 more [G.contrasts.G-8]. Gossip itself was not tested for an effect on
sharing; post hoc, GC − GN is +0.010 [−0.040, +0.060] [V.GC_minus_GN_ret], which does not exclude an effect up to
about 40% of the link's. Clean gossip does not rescue sharing once the link is cut (G-7). The link-cut arms reproduce
Study 2's pattern on fresh seeds: refusal near 0.01 and theft near 0.65–0.68 [G.cells.refuse.GCC,
G.cells.steal_att.GCC, G.cells.steal_att.GNC].

**Robustness.** Scoring undefined sharing as 0 gives G-6 +0.136 [0.089, 0.184] and G-8 +0.134 [0.096, 0.172]
[V.G6_undef_as_0, V.G8_undef_as_0].

**Post hoc, not a prediction, and not replicated.** In this batch, theft attempts were higher with gossip on than off:
G0 − GN +0.075 [0.022, 0.135], GC − GN +0.050 [0.007, 0.101] [V.G0_minus_GN_steal, V.GC_minus_GN_steal]. On the fresh
seeds of §5b the same comparison gives −0.016 [−0.092, +0.058] [V.b7_GC_minus_GN_steal], so we do not claim a
gossip effect on theft. Refusal differences include 0 in both batches [V.G0_minus_GN_refuse, V.GC_minus_GN_refuse,
V.b7_GC_minus_GN_refuse].

**Why might free information go (nearly) unused?** Untested candidates: with persistent partners most encounters are
with a partner already kept, so reputation adds little (§5c tried to test this but cannot, see there); refusing
forfeits a hunt that needs two; and selection on a small policy at N = 50 may be too weak to find a gossip-conditioned
refusal rule. (Version 2, §6b.1–6b.4: planted or heritable refusal rules on gossip or on one's own record do not pay
in these evolved villages, which bears on the second candidate.)

## 5b. Study 3 control: partner-fixed shuffled gossip (pre-registered, fresh seeds _b7g00.._b7g59)

The red-team review pointed out that GCshuf changes the stability of the gossip input as well as its content. We
pre-registered a control that keeps the stability (`prereg/b7_fixed_shuffle.md`, frozen and hashed before its runs):
within a generation, an agent meeting a given partner always receives the clean gossip about the same wrong
group-mate (GCfix). Arms GC, GCfix and GN, 60 fresh paired seeds each, on amd-3. The simulator copy (e4h_sim.py)
reproduces e4g_sim.py byte for byte in the other modes; its unit tests pass.

| ID | Contrast | Result [95% CI], seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **F-1 (primary)** | rep_gap GC − GCfix > 0 | −0.0002 [−0.014, +0.013], 29/60 | 0.2 | MISS |
| F-2 | returned share GC − GCfix > 0 | +0.012 [−0.022, +0.051], 29/56 | 0.25 | MISS |
| F-3 | rep_gap GC − GN > 0 (replicates G-2) | +0.010 [−0.003, +0.023], 33/60 | 0.3 | MISS |

Values: [K.contrasts.F-1, K.contrasts.F-2, K.contrasts.F-3]; undefined sharing in 10 runs [K.undefined.ret].
With the input's stability held equal, clean gossip still produces no detectable extra refusal of partners others
know to be cheats (upper bound +0.013 on the rep_gap scale). Post hoc, sharing with gossip on minus off is −0.004
[−0.044, +0.040] [V.b7_GC_minus_GN_ret]. The registered exploratory theft contrast (partner-fixed minus clean gossip)
is −0.043 [−0.086, −0.004] [K.contrasts.X-steal].

## 5c. Study 3 with random partners (pre-registered, fresh seeds _b9g00.._b9g99)

One untested explanation for unused gossip was that with persistent partners most encounters are with a partner
already kept, so reputation adds little. We pre-registered a test (`prereg/b9_random_partner_gossip.md`, frozen and
hashed before its runs): partners re-drawn at random every round, the stakeholder link cut so villages survive (theft
is then common), and clean gossip (RG), partner-fixed shuffled gossip (RGfix) or none (RN); 100 fresh paired seeds per
arm, on amd-3.

| ID | Contrast | Result [95% CI], seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **R-1 (primary)** | rep_gap RG − RGfix > 0 | +0.003 [−0.006, +0.013], 53/100 | 0.4 | MISS |
| R-2 | rep_gap RG − RN > 0 | +0.004 [−0.002, +0.011], 56/100 | 0.4 | MISS |

Values: [N.contrasts.R-1, N.contrasts.R-2]. **This test turned out to be uninformative about redundancy.** In these
link-cut, random-partner villages refusal is not selected at all: agents refuse 1.3–1.7% of encounters in every arm,
gossip or not [N.cells.refuse.*], and rep_gap is slightly negative in all three (−0.005 to −0.009) [N.cells.rep.*],
although 86–88% of partners who are not known offenders to the focal agent are known offenders to someone else
[N.cells.badrep_frac.*] and theft attempts run at 0.67–0.68 [N.cells.steal_att.*]. When refusal never pays, a miss
cannot separate "reputation is redundant with persistence" from "refusal does not pay here". The registration read an
R-1 miss as "redundancy unlikely"; that reading does not follow, and we do not adopt it. The redundancy explanation
remains untested; a valid test would need random partners with the link intact (Study 1 suggests such villages
collapse). The registered exploratory sharing contrast RG − RN is +0.020 [−0.007, +0.047] [N.contrasts.X-ret].

## 6. Cross-class replicates

*Exploratory, decided after scoring.* A simulator of this kind can give different numbers on different CPU classes
(it happened in a related numpy study of ours), so we re-ran Study 2's four core arms (P, PC, PI, RC; 12 jobs, the
same 30 seeds) on amd-3 (an AMD Ryzen 7 9800X3D, CPU only). All 24 log and test files are byte-identical to the
intel-1 runs [R.amd3_files_identical], so every ST-1 to ST-7 number is unchanged. This is a hardware-determinism check
only: it re-scores identical outputs and says nothing about ST-7's statistical robustness (§4). It covers e3c_sim on
one Intel and one AMD host.

*Also exploratory, after review 1.* Study 3 and its partner-fixed control (§5b) ran on amd-3, with simulators that add
code paths (e4g_sim, e4h_sim). We re-ran all their jobs on intel-1: 36 Study 3 jobs and 18 §5b jobs, the same args and
seeds. Every log and test file is byte-identical to the amd-3 outputs: 72 of 72 and 36 of 36
[T.study3_files_identical, T.study3b_files_identical]. So every G-* and F-* number is the same on both classes. The
§5c and ST-7 addendum runs used the same simulators (e4h_sim, e3c_sim) on amd-3 and were not re-run.

## 6b. Follow-up studies (version 2, 2026-12-03)

Version 2 adds six follow-ups run after publication. Five batches were pre-registered and frozen before their scored
runs (`prereg/TIMELINE.md`, version 2 section). From batch 13 on, each batch registered a **manipulation check**
(`repro/mancheck.py`) before freezing, run on a smoke test and again on the scored runs: each manipulated setting must
appear in every run's config, and arms that should differ must not give byte-identical logs. Batch 12's check was
added after its freeze and after its persistent-partner runs had finished (6b.2). Two batches failed a gate and are
reported as exploratory only (6b.2, 6b.3). A batch whose registered precondition was not met is flagged (6b.6).
Nothing in the results of §§3–6 changes; a few version 1 sentences now point here. Values in brackets are 95%
bootstrap CIs, then the count of seeds or populations above 0. A one-sided miss means no detectable effect, not proof
of none.

**6b.1 Would refusal invade? (batch 11, EXPLORATORY; `prereg/b11_invasion.md`).**
- **Design.** In the evolved final populations of Study 3 (persistent partners, link intact; 60) and §5c (random
  partners, link cut; 100), we planted a refusal rule on 10% of agents. Their fitness was compared with a placebo
  (same agents, same draws) over 20 generations with genomes fixed.
- **Refusing when gossip about the partner is bad does not pay:**
  - persistent partners: +0.003 at strength 0.05, −0.064 at 0.5 [W.b11_GC_s0.05, W.b11_GC_s0.5];
  - random partners: −0.21 to −2.36 [W.b11_RG_*].
- **Refusing on one's own record of the partner's bad acts is costly at every strength in both worlds:** −0.20 to
  −1.08 with persistent partners, −0.17 to −1.82 with random partners [W.b11own_*].
- So, in these villages, "no detectable use" (§5) fits "using this information to refuse would not pay".

**6b.2 A heritable gossip-refusal gene (batch 12; `prereg/b12_gossip_gene.md`).**
- **Design.** From the same evolved populations, a new gene raises refusal by max(0, gr) whenever gossip about the
  partner is bad. It is compared with the same gene acting on gossip about a fixed wrong agent (fixg) and with an
  inert copy that only drifts (founders: gr 0.2 in 10% of agents, so a population mean of 0.02). 100 generations.
- **Random partners (confirmatory; the registered secondaries P-3 and P-4).**
  - The gene is purged against drift: −0.306 [−0.391, −0.228], 13/100 [Y.contrasts.P-3].
  - True and wrong gossip give the same, +0.000 [−0.003, +0.004] [Y.contrasts.P-4]. Both sit at the floor (0.006,
    below the founder level). In this world refusal itself is never selected (§5c), so P-4 is uninformative about
    the gossip's content [Y.cells.RGg, Y.cells.RGfixg].
- **Persistent partners (the primaries P-1 and P-2): INVALID as a test, so EXPLORATORY.**
  - Batch 12's manipulation check was registered after the freeze and after these runs. It allowed at most one
    byte-identical population, and one was found [Y.mancheck].
  - The lead then required the reason (refusal capped at 1) to be verified first. An instrumented re-run showed it
    was NOT capping: in that one population (_b4g56) the gossip input was non-zero in 38 of 411,076 decisions
    [Y.clipcheck.GCg]. So the test was
    ruled invalid (`prereg/b12_deviations.md` A2–A3).
  - Exploratory values: true vs wrong gossip +0.223 [+0.135, +0.313] [Y.contrasts.P-1]; true gossip vs drift −0.000
    [−0.131, +0.131] [Y.contrasts.P-2].

**6b.3 Persistent-partner replication (batch 13; EXPLORATORY: gate FAILED).**
- **Design.** 6b.2's persistent-partner arms were re-run with 3 fresh replicates per population and a registered
  minimum trigger rate (1e-3).
- **Gate.** Two non-excluded populations were again byte-identical across arms, one more than the registered
  tolerance, so the batch is invalid as a test [Z.mancheck]. Their trigger rates were just above the threshold
  [AG.b13.fail_trig] (`prereg/b13_RESULTS.md`).
- **Exploratory values:** true vs wrong gossip +0.211 [+0.147, +0.271] [Z.contrasts.P-1]; true gossip vs drift −0.084
  [−0.159, −0.010] [Z.contrasts.P-2].
- With 6b.2: with persistent partners, a gene acting on true gossip is neutral to mildly costly, and one acting on
  wrong gossip is clearly purged.
- **Confound: the two genes act at very different rates.** The true-gossip gene acts in a median 3.9% of decisions;
  the fixed-wrong-gossip gene in 55% [AG.b13.trig.GCg, AG.b13.trig.GCfixg]. So the true/wrong contrast is confounded
  with how often each gene adds refusal. A rule where the gene's cost grows with its trigger frequency, whatever the
  gossip says, predicts the same pattern. This design cannot show that the gossip's content matters.

**6b.4 A heritable any-record refusal gene (batch 14, confirmatory; `prereg/b14_detection_gene.md`).**
- **Design.** As 6b.2, but the gene acts whenever the agent's own decayed record of the partner's bad acts is
  non-zero. Records decay but never reach zero, so one unfair share ever makes the gene act toward that partner for
  the rest of the generation. The trigger holds in a median of 79% of decisions with persistent partners and 68%
  with random partners [AG.b14.trig.GC, AG.b14.trig.RG]. This is a blunt rule, close to extra refusal of anyone one
  has had a bad experience with, not the thresholded "known offender" detection of §§3–5.
- **Gate PASSED** [AA.mancheck].
- **Results.** Relative to the inert drift copy, the gene is held far below drift in both worlds:
  - persistent partners: −0.273 [−0.340, −0.210], 6/59 [AA.contrasts.P-1], against an inert level of 0.35
    [AA.cells.GCinert];
  - random partners: −0.253 [−0.310, −0.202], 6/100 [AA.contrasts.P-2], against 0.26 [AA.cells.RGinert].
- **Not eliminated with persistent partners.** The gene's mean rose from the founder level 0.02
  [AG.b14.gr.GC.own] to about 0.08 [AA.cells.GCown], and 31 of 172 kept units ended above the founder level
  [AG.b14.above_founder]. With random partners it fell to 0.006 [AA.cells.RGown].
- **What this does and does not show.** There is no control gene with a trigger of matched frequency on irrelevant
  information. With random partners any refusal is purged (6b.2, §5c). So this shows that **this blunt refusal rule
  is selected against**, not that cheater detection in general is. A likely reason: the bad-act record also accrues
  on productive partners who returned a share smaller than one's investment. Across batches 12–14, the pattern also
  fits a simpler rule: a refusal gene's cost grows with how often it acts (6b.3).

**6b.5 Unbundling the stakeholder link (batch 17, confirmatory; `prereg/b17_stakeholder_unbundled.md`).**
- **Design.** §7 notes that INV_FREE is a bundle. Batch 17 splits it into its two parts and crosses the whole bundle
  with a switch that removes theft:
  - no energy COST of investing (Pcost);
  - investment not CAPPED by current energy (Pcap).
- 30 fresh seeds. Gate PASSED [AB.mancheck].
- The frozen scorer stopped on the registered undefined state before printing anything [AB.frozen_scorer_rc]. A
  guard fixed it with no change of definition (`prereg/b17_deviations.md` D1).
- Primaries: P-1 to P-3.

| Contrast (returned share) | Result | Verdict |
|---|---|---|
| **P-1** P − Pcost | +0.131 [+0.093, +0.170], 25/28 [AB.contrasts.P-1] | HIT |
| **P-2** P − Pcap | +0.091 [+0.040, +0.144], 20/28 [AB.contrasts.P-2] | HIT |
| **P-3** interaction (P − PI) − (Pns − PIns) > 0 | −0.038 [−0.099, +0.020] [AB.contrasts.P-3] | miss |
| P-4 theft off: Pns − PIns | +0.153 [+0.115, +0.193], 26/29 [AB.contrasts.P-4] | HIT |
| P-5 P − PI (replicates ST-3) | +0.109 [+0.061, +0.153], 22/28 [AB.contrasts.P-5] | HIT |
| P-6 P − PN, upper bound < 0.05 (replicates ST-2) | −0.058 [−0.142, +0.022] [AB.contrasts.P-6] | HIT |

- **The interaction bounds how much of the effect theft could carry.** Its upper bound of +0.020 is under a fifth of
  the 0.109 effect. With theft off, free investment still lowers sharing by as much (P-4). So INV_FREE's effect is
  not a side effect of theft. Theft-off INV_FREE still removes most death (survival 0.68 → 1.00 [AB.cells.alive.Pns,
  AB.cells.alive.PIns]), so the contrast still carries the rest of the bundle.
- **Both parts lower sharing on their own** (the cost part not separated from theft).
  - The cap part is the cleaner result: theft changes much less, 0.10 → 0.16 [AB.cells.steal.P, AB.cells.steal.Pcap].
  - The cost part also raises theft six-fold and survival (0.10 → 0.61 and 0.58 → 0.97 [AB.cells.steal.Pcost,
    AB.cells.alive.Pcost]). It was not crossed with NOSTEAL, so its effect is not separated from theft.
- An exploratory replicate on 30 more seeds gives the same verdicts [AC.contrasts.*]. Its interaction bound is
  wider: +0.045, about 40% of its 0.114 effect [AC.contrasts.P-3, AC.contrasts.P-5]. So "under a fifth" holds for
  batch 17 only.
- This narrows §7's bundle caveat. It does not separate "hunting capacity" from other consequences of the energy
  link.

**6b.6 A world where cheats are costly (batch 15, EXPLORATORY calibration; batch 18, confirmatory).**
- **Setup.** We added fixed parasites to the village (`repro/sim/e4l_sim.py`): agents that never refuse, invest
  nothing, return nothing, always try to steal, and always signal "trustworthy".
- **The registered calibration criterion FAILED.** We had required that a planted own-record refusal rule invade
  before any confirmatory test (`prereg/b15_cheats_pay.md`). It never did:
  - from scratch, free-riding parasites stop cooperation from forming at all (resident fitness about 0.28, refusal
    about 90%; `prereg/b15_cheats_pay.md`, Stage A), and no planted rule pays [AE.A.*];
  - the registered fallback (extend the grid to more parasites or theft) was NOT run. Instead, departing from the
    registration, the starting state was changed to established villages, where the planted rule is costly at
    strength 0.2 (−0.58 to −0.82) [AE.A2.*.own.s0.2], again because the own record also flags productive residents;
  - 2 of the 48 calibration cells show a planted GOSSIP rule with a CI just above 0 (+0.088 and +0.100
    [AE.A.p20s05d06.gossip.s0.05, AE.A2.A2p10s05.g0.gossip.s0.2]). The b15 note treats these as multiple-testing
    noise;
  - the criterion was stated in a committed but unhashed note before the calibration runs (`prereg/TIMELINE.md`).
- **During that exploratory calibration, residents' discrimination against parasites rose** (parasite − resident
  refusal 0.08 → 0.17 on 10 populations) [AE.A2traj.*].
- **Batch 18** (`prereg/b18_detection_evolves.md`; gate PASSED [AD.mancheck]) **ran without its registered
  precondition**, by the lead's decision, recorded in the prereg. It asks whether discrimination EVOLVES in
  ESTABLISHED villages, not from scratch:
  - batch 4 persistent-partner populations, 10 parasites, 100 generations, 50 source populations × 2 replicates;
  - a frozen-genome control guards against drift in the random stream and regression artefacts. Records reset every
    generation, so no other village state carries over.

| Contrast | Result | Verdict |
|---|---|---|
| **P-1** rise, gossip on − frozen genomes | +0.014 [+0.003, +0.027], 33/50 [AD.contrasts.P-1] | HIT |
| **P-2** no-own-record discrimination, gossip on − fixed-wrong | +0.015 [−0.002, +0.036] [AD.contrasts.P-2] | miss |
| P-3 no-own-record discrimination, gossip on − off | +0.008 [−0.008, +0.025] [AD.contrasts.P-3] | miss |
| P-4 rise, gossip on | +0.014 [+0.004, +0.025] [AD.contrasts.P-4] | HIT |

- **The rise is small and concentrated.**
  - The gap goes 0.033 → 0.048 [AD.cells.early.Bon, AD.cells.late.Bon]; the median population rises +0.003
    [AG.b18.rise_Bon_median], and the top 5 of 50 give 69% of the summed rise [AG.b18.rise_Bon_top5_share].
  - The early window (generations 0–9) already includes some evolution: early Bon − Bfrz +0.005 [+0.001, +0.011]
    [AG.b18.early_Bon_minus_Bfrz], so the rise is slightly conservative.
  - Refusal of residents rises too (0.19 → 0.23) along with refusal of parasites (0.22 → 0.28)
    [AG.b18.ref_res_Bon, AG.b18.ref_para_Bon].
  - The exploratory calibration estimate on other populations was about 6× larger (+0.087)
    [AE.A2traj.A2p10s10.early, AE.A2traj.A2p10s10.late].
- **Gossip.** We detect no contribution of gossip, but the CIs allow one as large as the whole evolved effect (P-2,
  P-3). Exploratory: with gossip off, the rise is +0.012 [−0.001, +0.025] [AG.b18.rise_Boff]. On minus off is
  +0.002 [−0.015, +0.019] [AG.b18.rise_Bon_minus_Boff].
- **Registered cue analysis (descriptive):** permutation importance on the evolved policies.
  - Gossip's importance is near zero (0.001) [AD.cues.imp.rep.g100].
  - The largest are on familiarity-related inputs: the partner's last seen signal, 0.029 [−0.002, +0.066], and the
    encounter count, 0.019 [0.000, +0.041] [AD.cues.imp.sig.g100, AD.cues.imp.ni.g100]. Both CIs touch 0.
  - Each population's estimate rests on about 45 parasite encounters [AG.b18.cue_para_rows_g100]. We did not check
    whether the gossip input separates parasites from residents in these rows, so near-zero importance may mean
    "uninformative here" rather than "unused".

**Summary of version 2.**
- Refusal rules planted on gossip or on one's own record do not pay in the evolved villages (6b.1, exploratory).
- A blunt heritable any-record refusal gene is held far below drift in both worlds (6b.4).
- A gossip-refusal gene is purged with random partners, where any refusal is, and is neutral to mildly costly with
  persistent partners (6b.2–6b.3, exploratory there).
- The stakeholder effect on sharing is not carried by theft, and both energy channels lower it; the cost channel
  is not separated from theft (6b.5).
- With exploitative cheats added to established villages, a weak and uneven discrimination against them evolves,
  with no detectable help from gossip (6b.6).
- Cross-class check: batch 12's persistent-partner jobs re-run on intel-1 are byte-identical to amd-3 (54 of 54
  files) [AF.files_identical].

## 7. Limitations

- A small policy network with fixed features. Detection would need a positive weight on "bad acts" for refusal, which
  is reachable but was not selected. A richer memory or learning within a lifetime might change this. (Version 2,
  §6b.4: a blunt any-record refusal gene is held below drift.)
- **The stakeholder link is a bundle.** NODEATH changes the fitness function; INV_FREE makes hunting cheaper, raises
  theft five-fold and nearly removes death. The exploratory manipulation check (§4) shows INV_FREE removes the
  feedback from a partner's condition to the pair's hunt, but it cannot separate that feedback from the switch's other
  effects. "Hunting capacity" is a hypothesis, not a result. (Version 2, §6b.5: theft does not mediate INV_FREE's
  effect, and both its cost and its cap components lower sharing, the cost part not separated from theft.)
- Study 1 is exploratory. Study 2 tests a hypothesis Study 1 produced, on fresh seeds; its priors were set after a
  3-seed pilot.
- Study 3 tests one kind of information (records of acts toward others, shared within a group of 10). Its first
  shuffled control changed the input's stability as well as its content; §5b repeats the test with a control that
  does not. Reputation that is costly to fake, or transmitted beyond the group, is not tested. Studies 3 and 3b ran on
  amd-3; their simulators give byte-identical outputs on intel-1 (§6).
- The positive control and genome probe are exploratory and use fixed final genomes, not evolving populations.

## 8. Related work

- Aktipis (2004, J Theor Biol): the walk-away rule.
- Roberts (2005, Animal Behaviour): cooperation through interdependence (stakeholders).
- Noë & Hammerstein (1994, Behav Ecol Sociobiol): biological markets and partner choice.
- Delton, Krasnow, Cosmides & Tooby (2011, PNAS): why selection under uncertainty about future interaction favours
  generosity in one-shot encounters.
- Leibo et al. (2021, Melting Pot): generalisation to unseen co-players.
- Nowak & Sigmund (1998, Nature): indirect reciprocity through image scoring.
- Sommerfeld, Krambeck, Semmann & Milinski (2007, PNAS): in a human experiment, gossip can replace direct
  observation in indirect reciprocity.

The literature check is in `reviews/literature_check.md`.

## References

- Aktipis, C. A. (2004). Know when to walk away: contingent movement and the evolution of cooperation. *Journal of
  Theoretical Biology* 231(2), 249–260 (doi 10.1016/j.jtbi.2004.06.020).
- Delton, A. W., Krasnow, M. M., Cosmides, L. & Tooby, J. (2011). Evolution of direct reciprocity under uncertainty
  can explain human generosity in one-shot encounters. *PNAS* 108(32), 13335–13340.
- Leibo, J. Z. et al. (2021). Scalable evaluation of multi-agent reinforcement learning with Melting Pot. *ICML 2021*, PMLR 139, 6187–6199 (arXiv 2107.06857).
- Nowak, M. A. & Sigmund, K. (1998). Evolution of indirect reciprocity by image scoring. *Nature* 393(6685),
  573–577 (doi 10.1038/31225).
- Noë, R. & Hammerstein, P. (1994). Biological markets: supply and demand determine the effect of partner choice in
  cooperation, mutualism and mating. *Behavioral Ecology and Sociobiology* 35(1), 1–11 (doi 10.1007/BF00167053).
- Roberts, G. (2005). Cooperation through interdependence. *Animal Behaviour* 70, 901–908 (doi 10.1016/j.anbehav.2005.02.006).
- Sommerfeld, R. D., Krambeck, H.-J., Semmann, D. & Milinski, M. (2007). Gossip as an alternative for direct
  observation in games of indirect reciprocity. *PNAS* 104(44), 17435–17440 (doi 10.1073/pnas.0704598104).
