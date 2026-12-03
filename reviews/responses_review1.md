*Note added for draft 6:* two rows below describe draft 3 and are superseded: §5b now runs a partner-fixed shuffled control (M4), and §6 now shows e4g_sim and e4h_sim byte-identical on intel-1 (m6). See `responses_review2.md`.

# Responses to red-team review 1 (draft 2 -> draft 3, 2026-12-02)

The reviewer re-derived every number from the raw CSVs and found no mismatch. All added numbers are printed by
repro/reproduce_numbers.py (V.* = analysis/p7_review.py, Q.* = analysis/p7_posctl.py; both exploratory, after review).

| Item | Response |
|---|---|
| M1 ST-7 depends on the bootstrap seed; the replicate cannot test it | Agreed. ST-7 is now "HIT by the frozen scorer; indeterminate", with the seed sensitivity (lower bound > 0 in 49% of 200 seeds; t-interval lower −0.002) [V.ST7_seed_sensitivity.*]. The sentence implying the replicate supports quoting ST-7 is gone; §6 is a hardware check only. |
| M2 freeze timeline | Agreed that the record was inconsistent. The labels inside the frozen files were estimated, not read from a clock, and several are wrong. prereg/TIMELINE.md now gives commit times and runner-log times. Study 3: freeze commit 19:15:02, first scored job 19:15:12; the "7:20/7:25 pm" labels are wrong. 176567b is the commit holding the hashed code, c7b042f the one holding the frozen prereg (one second later). Study 1: Try 0 ran before the pass rule was committed (15:15:35), the grid after it; the paper now says so. test_e4g.py is shipped (hash matches). |
| M3 rep_gap not validated; G-9 uninformative | Agreed. Positive control added: a planted rule adding 5 points of refusal on bad gossip gives clean − shuffled +0.033 [0.024, 0.043] [Q.s0.05.clean_minus_shuf]; the evolved policy alone gives −0.016, matching G-1. Genome probe added: GC genomes refuse 1.7 points more at bad than good gossip [0.004, 0.032], other arms ≈ 0 [V.probe_*]. So clean gossip leaves a trace in the genomes that is too small for the readout. The headline now says "not used to refuse cheats" and reports the trace. The "own memory cannot produce the gap" sentence is corrected. G-9 is described as uninformative about gossip. |
| M4 GCshuf changes more than information | Agreed. §5 says GCshuf redraws its target every encounter and evolves a different regime (sharing GC − GCshuf +0.045 [−0.004, +0.098] [V.GC_minus_GCshuf_ret]; refusal 0.14 vs 0.18); G-1 compares regimes. The paired-stream claim is corrected (same start, streams diverge). A partner-fixed shuffled control is not run (it would need a new pre-registration). |
| M5 headline too strong | Title and abstract rewritten: "depends on a bundled stakeholder link … free gossip is not used to refuse cheats". "Through each other's hunting capacity" is removed from the title and called a hypothesis. "Removing gossip costs nothing" replaced by the post hoc GC − GN sharing CI (+0.010 [−0.040, +0.060]) [V.GC_minus_GN_ret]. The three-study sentence is replaced by a Studies 2-3 statement. |
| M6 bundle; PN depends on exclusions | Agreed. The abstract and §4 call the manipulation "cutting death and the investment cost together"; the PI confounds (survival 0.97, theft five-fold) are stated. PN sensitivity added: with collapsed villages scored 0, P − PN is −0.040 [−0.116, +0.040] [V.ST2_P_minus_PN_undef_as_0]; the PN increase is described as conditional on non-collapse. G-6/G-8 sensitivity reported (+0.136, +0.134). |
| m1 G-8 wording | Fixed: G-8 compares removing gossip with removing the link; the link costs 0.137 more. |
| m2 post hoc refusal/theft | Paired contrasts reported; only the theft effect is claimed [V.G0_minus_GN_steal, V.GC_minus_GN_steal]. |
| m3 "no population sent more to honest" | Rephrased to "by more than 0.02", noting three slightly positive trust-game cells. |
| m4 exploit in one setting only | Both settings given (0.61 and 0.31; random 0.25). |
| m5 two states | Four intermediate seed-runs mentioned [X.pilot.*]. |
| m6 cross-class generalisation | Limited to e3c_sim on one Intel and one AMD host; e4g_sim not cross-checked. |
| m7 pilots before priors/freeze | Both disclosed in §4 and §5. |
| m8 unlabelled numbers | Labelled (calibration means V.cal_means.*, early sharing V.b3_ret_gen0_9 = 0.45, cells F.cells.*, pay and false distrust E.*). "send ≈ 0" dropped (no shipped key). The "0.47" is now 0.45 (mean of generations 0-9). |
| m9 stale docs | README, prereg/README and the literature check updated. |
| m10 exclusions only in death-on arms | Stated in §5 with the 0-filled sensitivity. |
| Nits | "36 jobs of 10 seeds each"; GI_EXPERIMENTS reference removed from the paper; single term "difference in rep_gap"; Delton et al. described correctly; ST-7 printed as +0.00007. |
