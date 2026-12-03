# Red-team review: "Persistent partners keep sharing alive through each other's hunting capacity…" (draft 2, 2026-12-02)

Scope: `repo/paper.md` checked against `repo/prereg/`, `repo/repro/numbers.txt` and the raw CSVs in `repo/repro/runs/`.
I did not run any simulator. `rederive.py` (in this folder) recomputes every headline number from the CSVs. It uses only
numpy and csv, imports none of the authors' scorers and uses its own bootstrap seed. It runs in a few seconds and writes
no files. I also ran `reproduce_numbers.py` on a scratch copy of the repo, because it writes into `repro/`. Its output is
identical to the shipped `numbers.txt`.

## 0. Re-derivation summary (task 1)

**Every mean, n, positive-seed count and undefined-run list matches `numbers.txt`.** CIs agree within bootstrap Monte Carlo
error (≤0.002). The verdicts also match, with one exception: ST-7 (see M1).

| Item | Paper | Re-derived (own bootstrap) |
|---|---|---|
| ST-1 P−PC ret | +0.097 [0.047, 0.144], 24/30 | +0.0974 [0.0473, 0.1459], 24/30, HIT |
| ST-2 P−PN ret | −0.087 [−0.152, −0.024] | −0.0869 [−0.1517, −0.0244], n 27, HIT |
| ST-3 P−PI ret | +0.116 [0.075, 0.158], 26/30 | +0.1155 [0.0741, 0.1572], 26/30, HIT |
| ST-4 dgf PC | −0.015 [−0.026, −0.006] | −0.0149 [−0.0259, −0.0062], miss |
| ST-5 disc PC−P | +0.007 [−0.042, 0.050] | +0.0074 [−0.0429, 0.0504], miss |
| ST-6 PC−PCshuf | +0.028 [−0.009, 0.067] | +0.0281 [−0.0091, 0.0671], miss |
| **ST-7 PC−RC** | +0.045, lower bound +0.0001, **HIT** | +0.0450 [**−0.0000**, 0.0880], **miss** with my seed |
| G-1 … G-9 | as in the §5 table | identical means/n/pos; G-6 and G-8 HIT, all others miss |
| Study 3 cells | rep, ret, refuse, steal_att | identical (e.g. refuse GN 0.104, G0 0.208; steal_att GN 0.074) |
| Study 1 | disc −0.035…+0.020, exploit 0.61, A dgf −0.015 [−0.047, 0.007] (n 29) | identical |
| Calibration | 0/3 passing in all 7 village settings; survival 0.05→0.76; ret 0.05→0.26 | calA_p0 alive 0.046, ret 0.045; calA_p1 alive 0.764, ret 0.263; 0 passes everywhere |
| amd-3 replicate | 24/24 identical | 24/24 byte-identical |

The run configs match the registered arms. GN/GNC have GOSSIP_MODE=1; GC/GCshuf/GCC have K 8, SD 0; GCshuf has MODE 2;
GCC/GNC have NODEATH and INV_FREE.

## MAJOR

**M1. ST-7's HIT comes from the bootstrap seed, and the cross-class replicate cannot test it.** (§4 table row ST-7; §6)
- **Evidence.**
  - The frozen bootstrap (seed 12345) puts the CI lower bound at +0.0000677.
  - Across 200 other bootstrap seeds, the lower bound ranges from −0.0021 to +0.0014. It is above 0 in only 49% of them.
  - A t-interval gives a lower bound of −0.0018.
- **Why the replicate doesn't help.** §6 says "We quote ST-7 only because it held there." But the amd-3 outputs are
  byte-identical, and the scorer and its seed are fixed. So the replicate re-scores the same numbers and is bound to give
  the same answer. It says nothing about ST-7's robustness.
- **Fix.**
  - Report ST-7 as "HIT by the frozen scorer, but indeterminate: the verdict flips with the bootstrap seed".
  - Remove the sentence implying the replicate supports quoting it.
  - Keep §6 as a hardware-determinism check only.

**M2. The record does not support "frozen and hashed before any of its runs" (Study 3), and the Study 1 timeline is
inconsistent.** (Epistemic-status box, lines 11–13; §5 line 186)
- **Study 3 timeline.**
  - `prereg/b4_gossip.md` is dated 7:20 pm.
  - `b4_gossip.sha256` says "frozen … 7:25 pm, before any batch 4 run".
  - `b4_RESULTS.md` says the 36 jobs ran "7:15–7:35 pm". That is 5–10 minutes before the freeze.
  - With ~1 min per job and a 3-job cap, 36 jobs need about 12 minutes. A 7:25 start is barely possible, so a 7:15 start
    looks real.
- **Study 3 commit records disagree.** `b4_RESULTS.md` says the prereg was "frozen at c7b042f"; the hash file says
  "code commit 176567b".
- **A hashed file is missing.** The hash file lists `test_e4g.py`, which §2 relies on for the byte-identity claim, but the
  repo does not ship it.
- **Study 1 timeline.**
  - The calibration was "declared before the grid ran". Its records are timed 5 pm (Try 0) and 6 pm (grid).
  - Yet the main grid was scored at 4:25–4:30 pm (`b2_deviations.md`, `b2_RESULTS.md`).
  - Study 2 was scored at 5:10 pm, while its prereg is dated "evening".
- **Fix.**
  - Publish the git log (commit times for the freeze commits) and the job-runner timestamps, and fix the times.
  - Ship `test_e4g.py`.
  - If any Study 3 job started before the freeze commit, say so and explain why the predictions could not have been
    affected.

**M3. rep_gap is not shown to detect gossip use (no positive control), and G-9 cannot detect it at all.** (§2 lines
113–116; §5 lines 217–222; abstract lines 53–55)
- **The readout doesn't match the input.**
  - "badrep" is binary: at least one other group-mate holds gn ≥ 0.5 about the partner (`e4g_sim.py:247`).
  - The policy instead sees tanh(mean(gp−gn)) over all 8 group-mates.
  - A partner who cheated one mate but helped the rest gets positive gossip but still counts as "badrep". A policy that
    refuses on low gossip could therefore barely move rep_gap.
- **"Its own memory cannot produce the gap" (line 115) is false as stated.**
  - The readout excludes only partners with gn ≥ 0.5 in the focal agent's own record.
  - Records below that threshold, and the good-act and encounter counts, still feed the policy.
- **The readout mainly tracks something other than gossip.**
  - rep_gap is highest in the link-cut arms, including the gossip-off one: GNC 0.050, GCC 0.050, against GC 0.022.
  - Paired GCC−GC: +0.028 [+0.009, +0.050].
  - Across runs, rep_gap is uncorrelated with refusal level (r = −0.06).
- **G-9 is uninformative about gossip.** In the zoo test the gossip input is pure noise, and exactly 0 when σ = 0
  (`e4g_sim.py:465`; prereg "Simulator"). So the zoo test contains no gossip to use. "Nothing transfers to the zoo test
  (G-9)" (line 220) cannot count as evidence that gossip goes unused.
- **Fix.**
  - Add a manipulation check: plant a hand-coded agent or sub-population that refuses on rep < 0 and show that rep_gap and
    the G-1 contrast detect it.
  - Alternatively, report the refusal probability as a function of the rep input the agents actually saw, or probe the
    final genomes for ∂refuse/∂rep.
  - Drop G-9 from the gossip argument, and correct line 115.

**M4. The GCshuf control changes more than partner-specific information.** (§2 lines 110–112; §5; abstract line 54)
- **What the control changes.** Each encounter redraws a random other group-mate C, so the shuffled input changes from
  one encounter to the next, while GC's input is stable for a kept partner. The two inputs therefore act differently as
  drives. The shuffled input also still carries group-level reputation, and its gossipers include the partner itself
  (`e4g_sim.py:171–196`).
- **The populations evolve differently.**
  - Sharing is lowest in GCshuf among the link-intact arms: 0.212, against GC 0.253. Paired GC−GCshuf ret: +0.045
    [−0.003, +0.099].
  - Refusal is 0.14 against 0.18.
  - G-1 therefore compares rep_gap between populations with different base rates.
- **The paired-stream claim is overstated.** "Every arm sees the same main random stream" (line 111) holds only until
  deaths or refusals differ, because the number of draws per round depends on pairing. Seed pairing gives common starting
  conditions, not common random numbers.
- The direction of the G-1 null is robust. But "no more than when the gossip is about the wrong agent" should be read as
  a comparison with a different evolved regime, not as clean isolation of information.
- **Fix.** Say this in §5, report the GC−GCshuf sharing difference, and add a "frozen shuffled" control: a partner-fixed
  random target, which keeps the input's autocorrelation.

**M5. The headline wording is stronger than the evidence (title, abstract lines 59–60, §5 line 225).**
- **"Across three studies, sharing … rests on interdependence, not on information about partners, even when that
  information is free."**
  - Study 1 has no interdependence manipulation.
  - No registered test in Study 3 asks whether information affects *sharing*. G-1 to G-4 concern refusal.
  - The only relevant registered test, ST-6, missed, and a miss is not evidence of absence.
- **"Removing gossip costs nothing" is an untested null.** Post hoc, GC−GN ret is +0.010 [−0.040, +0.062]. The CI does
  not exclude a gossip effect of ~40% of the G-6 effect.
- **"Through each other's hunting capacity" (title, abstract line 44) rests on ST-3 alone.**
  - Study 3 cuts both links, so it cannot speak to hunting capacity.
  - ST-3 is confounded with wealth and theft: theft goes from 0.13 to 0.64 under INV_FREE, which §7 admits.
  - PI also nearly removes death: alive 0.97, against 0.49 in P.
- The epistemic box says "statements about mechanism are hypotheses", but the title states one as fact.
- **Fix.**
  - Title: e.g. "…sharing depends on interdependence links, not on cheater detection; free gossip is not used to refuse
    cheats".
  - Make the last abstract bullet: "Studies 2–3 show sharing depends on the bundled stakeholder link; Study 3 finds clean
    gossip is not used for refusal".
  - Replace "costs nothing" with the CI.

**M6. The "stakeholder link" is a bundle, and "removing death raises sharing" depends on excluding collapsed villages.**
(abstract lines 40–46; §4 lines 176–182)
- **Each cut changes more than the link.**
  - NODEATH also changes the fitness function, to 1 + e/5.
  - INV_FREE raises theft five-fold and survival from 0.49 to 1.0.
  - No readout measures the feedback itself, i.e. a partner's energy predicting the carrier's next hunt yield.
- **The PN result depends on the exclusions.**
  - ST-2 excludes 3 PN villages that collapsed into universal refusal.
  - Scoring those runs as 0 sharing gives P−PN = −0.040 [−0.119, +0.041].
  - ST-2 still HITs by its rule (upper bound < 0.05). But "removing death alone raises it (−0.087)" is no longer supported.
- **Fix.**
  - Call the manipulation "cutting death + investment cost" in the abstract.
  - Add the sensitivity analysis.
  - Present the PN increase as conditional on the village not collapsing.
- For comparison, G-6 and G-8 are robust to the same check (undefined set to 0): +0.136 [0.089, 0.185] and +0.134
  [0.096, 0.172].

## MINOR

- **m1 (§5 line 226).** "Removing the link costs 0.14 (G-8)" is wrong. The cost of removing the link is G-6, 0.147.
  G-8 = GN−GCC = (link cost) − (gossip cost); the identity holds on the common seeds (+0.138, n 57). The abstract's
  phrasing (line 57) is correct; make §5 match it.
- **m2 (§5 lines 230–233).** "Gossip changes overall behaviour" is only half supported. The paired tests the authors did
  not run give:
  - refusal G0−GN +0.104 [−0.011, +0.218] and GC−GN +0.077 [−0.033, +0.190]: not shown;
  - theft G0−GN +0.075 [+0.022, +0.136] and GC−GN +0.050 [+0.007, +0.100]: supported.

  Report the paired post hoc contrasts and claim only the theft effect.
- **m3 (abstract line 35; §3 line 134).** "No population … sent more to an honest partner than to cheaters" is literally
  false for three trust-game cells whose CIs exclude 0:
  - E3B B +0.0025 [+0.00002, +0.0073];
  - E3B Bshuf +0.018 [+0.005, +0.034];
  - E3B5 Bshuf +0.007 [+0.002, +0.012].

  Rephrase as "none discriminates by more than 0.02".
- **m4 (abstract line 37; §3 line 135).** "Exploited at 0.61 against 0.25" reports setting e3b only. At e3b5, exploit is
  0.31, close to random (0.25). Give both settings.
- **m5 (§3 lines 126–128).** "Villages ended in one of two states" hides four intermediate seed-runs (alive / refuse):
  - c5 s2: 0.15 / 0.32;
  - c2 s1: 0.08 / 0.09;
  - c3 s1: 0.04 / 0.54;
  - c4 s3: 0.04 / 0.39.
- **m6 (epistemic box lines 16–18; §7 line 259).** "For this simulator the two classes agree byte for byte" generalises
  from one AMD host and from e3c_sim only. The authors' own b2 prereg §6 found two AMD hosts disagreeing for a numpy sim.
  e4g_sim's new code paths (MODE 2 side stream, K = 8) were never cross-checked. Say "e3c_sim gave identical outputs on
  intel-1 and amd-3".
- **m7 (§4).** The paper does not disclose that the Study 2 probabilities were set after a 3-seed pilot that already
  showed the PI drop (b3 prereg §3–4). It also omits that the Study 3 pilot (7:11–7:13 pm) preceded the freeze. Both are
  in the prereg but not in the paper.
- **m8 (task 4, labels).** All 40 bracketed labels exist in `numbers.txt`. These numbers carry no label:
  - line 37: 0.25 (needs E.E3B.exploit.A@rand);
  - line 128: 0.55–0.79;
  - line 136: send ≈ 0, false distrust 0.99, and 1.52 vs 1.37 (E.E3B.pay.*, E.E3B.false_distrust.B);
  - line 157: 0.47, ~0.21, ~0.10;
  - lines 33 and 42: the calibration means 0.05/0.76/0.05/0.26 and the cells 0.21→0.11 (only per-seed X.pilot values or
    contrast keys are cited).

  The value 0.47 is in no label at all. Re-derived, gen-0 ret ≈ 0.50 and the gen 0–9 means are 0.42–0.48.
- **m9 (stale docs).**
  - `README.md` describes one confirmatory study and omits e4g_sim.
  - `prereg/README.md` says PIT "ran only the exploratory §5 replicate" (it ran all of Study 3, and the section is now §6).
  - Nowak & Sigmund 1998 and Sommerfeld et al. 2007 are missing from `reviews/literature_check.md`.
- **m10 (§5 line 198).** Undefined-sharing exclusions can only fall in arms where death is on: 2 GC runs excluded, 0 GCC.
  The bias is harmless here (see M6), but state it.

## NITS

- §5 line 186: "36 jobs, 6 arms × 60 seeds" means 10 seeds per job; say so.
- Line 71: "GI_EXPERIMENTS E3 in our programme" is a private reference; remove it.
- Abstract line 54: "refusal gap" is a difference of rep_gaps; use one term.
- §8: Delton et al. 2011 is about discriminating one-shot from repeated encounters, not partner discrimination; reword.
- ST-7 "+0.0001" is 0.0000677; print "+0.00007" (moot once M1 is fixed).

## References (task 5): 5 spot-checked, all bibliographically correct

- **Aktipis 2004**, J Theor Biol 231:249–260, doi 10.1016/j.jtbi.2004.06.020. Correct; the walk-away rule as claimed.
- **Roberts 2005**, Anim Behav 70:901–908, doi 10.1016/j.anbehav.2005.02.006. Correct; interdependence/stakeholders.
- **Nowak & Sigmund 1998**, Nature 393:573–577, doi 10.1038/31225. Correct; image scoring.
- **Sommerfeld, Krambeck, Semmann & Milinski 2007**, PNAS 104(44):17435–17440. Correct; gossip as an alternative to
  direct observation (a human experiment).
- **Delton, Krasnow, Cosmides & Tooby 2011**, PNAS 108(32):13335–13340. Correct citation, but the paper's description is
  off (see nits).

## Overall verdict

**Major revision.**

**What holds.** The numbers are fully reproducible from the raw CSVs, and every registered verdict except ST-7 holds
independently. The two strongest results are robust:
- ST-1/G-6: cutting the bundled link roughly halves sharing.
- G-1: clean gossip does not raise refusal of others' cheats relative to controls.

**What must change before submission.**
- Make ST-7 indeterminate (M1).
- Document the freeze timeline and ship the missing test (M2).
- Show that rep_gap could detect gossip use, and remove G-9 from the gossip argument (M3).
- Qualify the shuffled control (M4).
- Scale the title and abstract back to what was tested: a bundled link, not "hunting capacity"; information unused for
  refusal, not "irrelevant to sharing" (M5, M6).
