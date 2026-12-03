# Red-team review 2: "Sharing between persistent partners depends on a bundled stakeholder link, not on cheater detection, and free gossip is not used to refuse cheats" (draft 5, 2026-12-02)

**Scope.** I checked `repo/paper.md` against `repo/prereg/`, `repo/repro/numbers.txt`, the simulator source and the raw
CSVs. The focus is everything added since review 1: §5b (batch 7), §5c (batch 9), the ST-7 addendum (batch 3a), the
manipulation check (batch 8), the positive control and genome probe, the §6 Intel replicates, `prereg/TIMELINE.md`, and
the rewritten title and abstract.

**How I checked.**
- No simulator was run. `p7_posctl.py` was not run, so the Q.* numbers are checked for internal consistency only.
- `rederive.py` (in this folder) recomputes every headline number from the CSVs, NPZ and hash files.
  - It uses only numpy and csv and imports none of the authors' scorers or simulators.
  - The genome probe uses my own forward pass of the 6-4-6 network.
  - Bootstrap: my own implementation, seed 777, plus the authors' seed 12345 on a fresh generator, plus a t-interval.
  - Run time is about 1 minute. It writes nothing.
- I ran `reproduce_numbers.py` on a scratch copy of the repo with the `p7_posctl.py` line commented out. All 670 output
  lines are identical to the shipped `numbers.txt` except the Q.* lines, which it reads from the shipped
  `p7_posctl.json`. All registered hashes matched.

## 0. Re-derivation summary (task 1)

**Every mean, n, count of positive seeds and list of undefined runs matches `numbers.txt` exactly. Every verdict
re-derives.** CIs agree within bootstrap Monte Carlo error (≤ 0.002).

| Item | Paper / numbers.txt | Re-derived (seed 777; t-interval) |
|---|---|---|
| ST-1 … ST-6 | as in the §4 table | identical means, n and pos; same verdicts |
| ST-7 PC−RC | +0.045, lower bound +0.00007 | +0.0450 [+0.0009, 0.088]; t [−0.0018, 0.092]; lower bound > 0 for 49% of seeds 1..200 (range −0.0021..+0.0014) |
| A-ST-7 (100 new seeds) | +0.0068 [−0.018, +0.033], 53/100, UNRESOLVED | +0.0068 [−0.0185, +0.0329], 53/100, UNRESOLVED; 0 undefined |
| ST-7 pooled 130 seeds (post hoc, mine) | — | +0.0156 [−0.0066, +0.0376] |
| G-1 … G-9 | as in the §5 table | identical means, n and pos (G-1 −0.0109, 23/59; G-6 +0.147, 44/58; G-8 +0.137, 52/59); same verdicts |
| F-1 / F-2 / F-3 | −0.0002 [−0.014, 0.013] 29/60; +0.012 29/56; +0.010 33/60 | identical; all miss. Undefined ret: the same 10 runs |
| R-1 / R-2 | +0.0026 [−0.006, 0.013] 53/100; +0.0041 56/100 | identical; both miss; 0 undefined |
| M.* fb_gap P / PN / PI / PC | 0.503 / 0.785 / 0.052 / 0.034 | identical. Log, test and test_summary are byte-identical to the batch 3 runs in all 4 arms |
| R.* amd-3 replicate | 24/24 | 24/24 byte-identical. The config `set` field differs in all 12 dirs (the disclosed trailing CR) |
| T.* intel-1 replicate | 72/72, 36/36 | 72/72 and 36/36 byte-identical |
| V.* (all keys the text cites) | see text | all identical (e.g. GC−GN ret +0.0101 [−0.040, 0.062]; ST-2 0-filled −0.0397; probe GC +0.0168 [0.0036, 0.0319]) |
| Configs b7/b9/b3a/b8 | as registered | all as registered (GCfix MODE 3; RG/RGfix/RN PERSIST 0 + NODEATH + INV_FREE; RN MODE 1). code_crc32 constant within each simulator; b3a e3c crc = batch 3 crc |

**One incidental positive.** Batch 8 ran on amd-3, yet its shared columns match the intel-1 batch 3 runs byte for byte.
That makes it an extra cross-host check covering PN, which §6 never re-ran.

## MAJOR

**M1. §5c cannot test the "redundancy" explanation. "Unlikely" and "where reputation should matter most" overclaim.**
(Abstract l. 62–63; §5 l. 301–302 "tested in §5c: unlikely"; §5c l. 325–340)
- **What the design changes.** To keep villages alive, b9 cuts the stakeholder link (NODEATH + INV_FREE) and
  re-pairs partners at random. In that regime, refusing a partner has almost no benefit and a clear cost.
  - Investment is free, so being under-shared costs nothing beyond the forgone share.
  - A refusal forfeits the hunt. The refuser is re-paired with a random group-mate, who is a known offender to someone
    86–88% of the time [N.cells.badrep_frac.*].
  - Rough per-encounter arithmetic (send ≈ 0.965 per agent): accepting is worth about 1.2 energy from the hunt, against
    about 0.24 expected theft loss.
- **What the data show.** Refusal is 1.3–1.7% in every arm, including gossip off [N.cells.refuse.*]. rep_gap is
  *negative* in all three arms (RG −0.005, RGfix −0.008, RN −0.009; not reported in the paper).
  - The authors' own post hoc note says "refusal itself is not being selected here".
  - When refusal is selected against regardless of information, an R-1 miss cannot separate "reputation is redundant
    with persistence" from "refusal never pays".
  - The test changed two things relative to §5: partner turnover and the link.
- **The registration does not rescue the inference.** The registered reading (b9 prereg: "R-1 MISS → redundancy
  unlikely") is itself logically invalid. Registering an inference does not make it valid.
- **R-1 has no positive control.** The baseline refusal rate is near the floor and badrep covers almost the whole
  population. Nothing shows the readout could detect a gossip rule in this regime.
- **Fix.**
  - Keep R-1/R-2 as registered misses.
  - Replace "where reputation should matter most" and "the redundancy explanation is therefore unlikely" (abstract,
    §5, §5c) with: "In link-cut villages refusal is not selected at all (≈1.5%), so this test cannot tell redundancy
    from 'refusal does not pay'. The redundancy explanation remains untested."
  - Restore it to the untested list in §5's "Why might…" paragraph.
  - Stop counting §5c as a third independent confirmation of the headline (abstract l. 62).
  - A valid test needs random partners with the link intact, plus a positive control. Study 1's calA_p0 suggests such
    villages collapse, so it may not be feasible; say so.

**M2. The headline "free gossip is not used to refuse cheats" is categorical. The evidence supports "no detectable
use; a small trace".** (Title; abstract l. 55–63; §5 l. 257; §5b l. 320)
- **None of the three gossip tests registered a negative outcome.** G-1, F-1 and R-1 are one-sided "HIT if CI lower
  bound > 0" tests, so a miss is absence of evidence. Only the ST-7 addendum registered a negative rule.
- **The authors' own post hoc probe finds use, in the predicted direction.** GC genomes refuse more at bad than good
  gossip: +0.017 [0.004, 0.032], with the CI excluding 0 [V.probe_refuse_badrep_minus_goodrep.GC]. Probing a stranger
  at rep −1 vs +1 gives GC +0.056 [−0.005, 0.123] (my check).
- **Pooling the two registered on-vs-off replicates is borderline positive.** G-2 + F-3 (GC−GN rep_gap, 120 seeds,
  post hoc) gives +0.0081 [−0.0004, +0.017], 63/120.
- **The positive control calibrates only G-1** (see M3). F-1 uses a different control (MODE 3). R-1 is uninformative
  (M1).
- **Fix.**
  - Title and abstract: "…and free gossip is barely used to refuse cheats" or "…shows no detectable use of free gossip
    for refusal".
  - State the bounds actually excluded (G-1 upper +0.006, F-1 upper +0.013, on the rep_gap scale).
  - Say plainly that GC genomes carry a small positive gossip weight.
  - "Across three tests" → "two tests (§5, §5b); §5c is uninformative (M1)".
- This changes wording, not a verdict. But the title as written contradicts the paper's own probe.

**M3. The positive control shows the readout *can* see a planted rule in fixed genomes. It does not show what G-1's
bound excludes in evolved populations.** (Abstract l. 57–59; §5 l. 264–269; §7 l. 371)
- **The baseline is already negative.** At s = 0 the same GC genomes give clean − shuffled = −0.016
  [Q.s0.0.clean_minus_shuf]. These are genomes whose probe says they refuse *more* on bad gossip.
  - The contrast therefore does not track gossip use one-to-one. A planted 5-point rule moves it by about +0.049
    relative to that baseline, landing at +0.033.
  - G-1 compares two separately evolved regimes, whose baseline is unknown. §5 itself says GCshuf evolved a different
    regime. So "G-1's upper bound (+0.006) therefore excludes a gossip rule adding about 5 points or more" assumes the
    evolved regimes share the fixed-genome baseline.
- **Other limits.**
  - The control uses MODE 2 (redrawn shuffle). It does not cover F-1 (MODE 3) or R-1 (random partners, link cut).
  - n is 56, not "all 60 seeds", because 4 seeds were undefined.
  - Each seed contributes only 4 generations.
  - The Q.* numbers cannot be checked without running the simulator. I verified only that they are internally
    consistent and match `p7_posctl.json`.
- **A wider gap.** Fixed genomes say nothing about whether selection would *favour* a gossip rule. There is no
  invasion test, i.e. a gossip-refusing mutant planted into evolved GC or RG populations with its relative fitness
  measured. Without one, "not used" cannot be told apart from "useless here", and the "Why might free information go
  unused?" candidates stay open.
- **Fix.**
  - Reword: "In fixed final genomes a planted rule adding 5 points of refusal shifts the clean − shuffled contrast by
    about +0.05 (to +0.033). G-1's upper bound suggests no rule of that size evolved, if the evolved regimes share this
    baseline."
  - Correct "all 60 seeds" to 56.
  - Optionally add an invasion test. It is exploratory and needs no new prereg if labelled so.

## MINOR

- **m1. The manipulation check is near-tautological, and it measures only the first link of the stakeholder loop.**
  (§4 l. 206–214; §7 l. 362)
  - Under INV_FREE, investment does not read energy (`e3d_sim.py:237–241`), so fb_gap ≈ 0 holds by construction. The
    medians are 0.000 in PC and PI; the means of 0.03–0.05 come from a few seeds, up to 0.46. Energy then enters only
    through the policy's own-energy input.
  - The check shows that a poor partner lowers *this* hunt's success. It does not show that the carrier's *return*
    raises the partner's next hunt, which is the stakeholder mechanism.
  - P also has one seed near 0 (range 0.001–0.675).
  - Fix: say "by construction of the switch; it verifies the code path, not the return → partner-condition → future
    hunt loop". Report the medians and ranges [M.*.range].
- **m2. §5c misdescribes badrep_frac.** "86–88% of the partners an agent has no record of are known offenders to
  someone." The denominator is partners who are *not known offenders* to the focal agent (gn < 0.5,
  `e4h_sim.py:268`). That set includes partners the agent has records of.
  - The negative rep_gap cells are also unreported.
  - The registered exploratory X-ret (RG−RN +0.020 [−0.007, 0.047]) is unreported. So is a post hoc RG−RGfix sharing
    difference of +0.029 [+0.003, +0.055]. Neither changes a claim, but report the first, since it was registered.
- **m3. Review 1's M2 (provenance) is only partly fixed.**
  - TIMELINE cites git commits and runner logs (`runs/b4_pit.out`, `b3_pool.out`, …), but none is shipped, so the
    timeline cannot be checked.
  - Two hashed files are not shipped: `runs/b4_queue.json` (in `b4_gossip.sha256`) and `b3_queue.py` (in
    `b3_stakeholder.sha256`).
  - The TIMELINE row for the §5b Intel replicate says "same note" (commit 21:31:21). But `b4x_msi_replicate.md` dates
    the §5b addition 21:34, after that commit.
  - The new freezes are internally consistent: b7 at 21:05:37 with first run 21:05:48; b3a at 21:19:58 / 21:20:08; b9
    at 21:39:38 / 21:42:19. The hash files, results notes and TIMELINE agree on commit IDs and times, and every
    registered hash matches.
  - Fix: ship a `git log --format='%h %ci %s'` excerpt for the cited commits, the runner logs, and the two queue files.
- **m4. The epistemic box cites a review and responses that do not exist yet, and the responses file is stale.**
  - Line 20–21 says the paper "was red-teamed twice … `reviews/review2_*.md` on the final draft, with our responses".
    That certifies the final draft before this review exists.
  - `responses_review1.md` still says "A partner-fixed shuffled control is not run" and "e4g_sim not cross-checked".
    §5b and §6 now supersede both.
  - Fix: update after this review, and add a draft 3 → 5 change log.
- **m5. Study counts and framing are stale in several places.**
  - The title says "two pre-registered tests". The paper now has five pre-registered pieces: Study 2, Study 3, 3b, 3c
    and the addendum.
  - The README says "one exploratory study, two pre-registered confirmatory tests".
  - The epistemic box lists three studies and never says §5b, §5c or the addendum are pre-registered.
  - `reviews/literature_check.md` still claims the work "separates two stakeholder channels (survival vs hunting
    capacity)". That contradicts the bundle framing.
  - §2 lists only e3b, e3c and e4g; e4h and e3d are missing.
- **m6. Review 1's m8 is not fully fixed.**
  - §3 l. 137 "survival 0.55–0.79" is still unlabelled. It is supported by X.pilot.*.alive_end (0.545–0.791).
  - In the abstract, "0.21 to 0.11" and "0.25 to 0.11" carry only contrast labels. They are labelled in the body
    ([F.cells.ret.*], [G.cells.ret.*]); add the labels in the abstract too.
- **m7. Two different "frozen-seed" ST-7 lower bounds.** `numbers.txt` holds both F.PC_minus_RC_ret (lower bound
  0.0000677, shared generator) and V.ST7_seed_sensitivity.frozen (0.0000517, fresh generator), both called frozen.
  The paper quotes the first, which is correct. Rename the V key or drop its CI.

## NITS

- §5b/§5c tables print "miss" while §4/§5 print "MISS". Pick one.
- The registered exploratory X-steal in b7 (GCfix−GC −0.043 [−0.086, −0.004]) is not mentioned. Report it in one line
  next to the non-replicated theft effect.
- The README says the positive control runs in "about 30 s"; its docstring says 2–4 minutes.
- The `b9_score.py` docstring says "Adapted from…" twice.
- The §4 ST-7 addendum says "effects above about 0.03 are excluded". The upper bound is 0.0327, so write 0.033, as the
  results note does.
- I could not render or extract `paper.pdf` (no PDF tools here), so I could not confirm it matches `paper.md`. Rebuild
  it from the final `paper.md`.

## Task 2: the new pre-registrations

| Piece | Frozen before runs? | Rules applied as registered? | Exploratory kept apart? |
|---|---|---|---|
| b7 (§5b) | Yes: commit 21:05:37, first run 21:05:48; 6/6 hashes OK | Yes: F-1..F-3 miss; floor 30/60 met (n 60/56/60) | Yes. X-refuse and X-steal reported in the note; X-steal omitted from the paper (nit) |
| b3a (ST-7 addendum) | Yes: 21:19:58 / 21:20:08; 5/5 OK; e3c hash = batch 3 | Yes: UNRESOLVED; the paper states it correctly | Yes. The frozen ST-7 verdict is kept separate |
| b9 (§5c) | Yes: 21:39:38 / 21:42:19; 5/5 OK | Yes: R-1/R-2 miss, n 100 ≥ 50 | Verdicts yes. The *registered interpretation* is invalid (M1) |
| b8 (manipulation check) | Note before the runs (21:35:36 / 21:35:40); not hashed, as befits exploratory work | n/a | Labelled exploratory ✓; wording m1 |
| Intel replicates | Note before the runs; the §5b addition was timed after the commit (m3) | n/a | Labelled exploratory ✓ |

All three new designs were registered after batch 4 and review 1 were known. The preregs say so, and the paper says so.

## Task 4: review 1 follow-up

| Item | Status |
|---|---|
| M1 ST-7 | Fixed. Indeterminate, seed sensitivity reproduced (49%), §6 limited to hardware, addendum added |
| M2 timeline | Partly fixed: TIMELINE added, test_e4g shipped (hash OK); sources and two hashed queue files not shipped (m3) |
| M3 readout validity | Partly fixed: positive control and probe added, G-9 demoted, "own memory" sentence corrected; the control's reach is overstated (M3) |
| M4 shuffled control | Fixed: §5b uses a partner-fixed control; GC−GCshuf sharing reported |
| M5 headline | Mostly fixed; the new headline overreaches again (M1, M2) |
| M6 bundle and PN | Fixed: 0-filled sensitivity analyses reproduce exactly |
| m1, m2, m3, m4, m5, m7, m10 | Fixed |
| m6 cross-class | Superseded by the Intel replicate (verified 72/72, 36/36) |
| m8 labels | Partly fixed (m6 above) |
| m9 stale docs | Partly fixed (m5 above) |
| Nits | Fixed |

## Task 5: labels

The paper uses 90 distinct bracketed labels. Every one exists in `numbers.txt` (`M.*.identical_to_batch3` expands to
four existing keys), and each supports its number to the printed precision. Unlabelled numbers are listed in m6. Q.*
labels exist, but their values cannot be re-derived without the simulator (M3).

## Task 6: references (4 spot-checked against Crossref / PMLR; all correct)

- **Roberts 2005**, Anim Behav 70(4):901–908, doi 10.1016/j.anbehav.2005.02.006. Match. The issue number (4) could be
  added.
- **Leibo et al. 2021**, ICML, PMLR 139:6187–6199. Match. The PMLR page does not list the arXiv ID, so I did not verify
  it.
- **Delton, Krasnow, Cosmides & Tooby 2011**, PNAS 108(32):13335–13340, doi 10.1073/pnas.1102131108. Match. The doi
  could be added. The paper's description is now accurate.
- **Sommerfeld, Krambeck, Semmann & Milinski 2007**, PNAS 104(44):17435–17440, doi 10.1073/pnas.0704598104. Match.

## Overall verdict

**Numbers: clean.** Every number in the paper re-derives from the raw data, and every registered verdict (ST-1..7,
A-ST-7, G-1..9, F-1..3, R-1..2) holds independently. The hashes, configs and freeze-before-run timeline of the three new
pre-registrations check out. The byte-identity claims (R.*, T.*, M.*) are exact.

**Is anything MATERIAL? Yes, two claims, though no verdict.**
1. **The §5c interpretation (M1).** "The redundancy explanation is unlikely" and "where reputation should matter most"
   are not supported. In link-cut, random-partner villages refusal is never selected, so R-1 cannot test redundancy.
   This removes one of the "three tests" the abstract counts for the headline.
2. **The categorical headline (M2, M3).** "Free gossip is not used to refuse cheats" contradicts the authors' own genome
   probe (GC +0.017, CI excluding 0). The positive control licenses "no detectable use in G-1 at roughly the 5-point
   scale in fixed genomes", not "not used".

**Not ready to publish as is.** These are wording changes to the title, abstract, §5, §5b and §5c, and they need no
new runs. Make them, along with the stale-document and provenance fixes (m3–m5), and the paper is ready, as a minor
revision. The core results stand:
- cutting the bundled link roughly halves sharing (ST-1, G-6);
- detection never evolves;
- G-1 and F-1 detect no use of clean gossip for refusal.
