# Red-team review, paper 7 version 2 (draft 7), pass 1

Scope: only what version 2 adds: §6b, the "Version 2" paragraph of the abstract, the new bullet in the epistemic-status box, the pointer in §7, and how these connect to the version 1 text.
Method:
- Every headline number re-derived from the shipped logs by `rederive.py`, written from scratch. It imports no scorer and no simulator.
- Manipulation gates re-run with `mancheck.py`, from a scratch copy of `repro/`.
- All five v2 prereg hash files re-checked.
- Simulator source read: `e4n_sim.py` (which contains e4i–e4m), `b18_cues.py`, and all six scorers.
- No simulator was run, and nothing in `./repo` was modified.

## What checks out

- **Numbers.** I re-derived about 100 values and all of them match `repro/numbers.txt` to 4 decimals, including CIs and pos/n counts:
  - batch 14 P-1/P-2, the secondary no-exclusion contrasts, cells and excluded units;
  - batch 12 P-1..P-4 and cells;
  - batch 13 P-1..P-3 and excluded units;
  - batch 17 P-1..P-6, the interaction, cells and undefined runs;
  - batch 17r, all of the same;
  - batch 18 P-1..P-4 and every early/late/rise/nk_late cell;
  - cue importances, re-aggregated from the raw JSON.

  0 mismatches. One note: batch 12's CIs reproduce exactly only with the registered single-RNG draw order (P-1, P-2, P-3, P-4). With one RNG per contrast, the bounds of P-2/P-3 move by about 0.001.
- **Batch 12x byte identity.** All 54 of 54 merged files are byte-identical: `log.csv`, `test.csv` and `test_summary.csv` of the 18 `e4i_GC*_msi` jobs against the PIT originals. Each arm covers all 60 tags. The configs differ only in `INIT_GLOB`. [AF.files_identical] is confirmed.
- **Hashes.** Every file named in `b12/b13/b14/b17/b18_*.sha256` matches. The `.md`/`.py` files match only after CRLF→LF normalisation (Windows checkout); the JSON files match as shipped.
- **Gates** (re-run): b12 PASSED (as specified, with the 2% GC tolerance), b13 FAILED, b14 PASSED, b17 PASSED, b17r PASSED, b18 PASSED. This matches the results notes.
  - In b13, the two flagged r1 units (`_b4g15`, `_b4g41`) are byte-identical between GCg and GCinert. Their trigger rates are 1.87e-3 and 1.53e-3.
- **Configs.** All 1,380 v2 configs I audited carry the registered switches per arm:
  - b14: GC PERSIST on with the link intact; RG PERSIST off with NODEATH + INV_FREE; GR_TRIG 1 everywhere;
  - b17/b17r: the 7-arm switch pattern;
  - b18: GOSSIP_MODE 0/3/1/0 and FREEZE_G only in Bfrz; PARA_N 10, PARA_STEAL 1.0, PARA_SEND 0.
- **Batch 17 scorer deviation D1 is definition-neutral.** `diff b17_score.py b17_score_d1.py` shows only two changes:
  - a `k in v` guard in `Cells.vals()`;
  - `w.get(k, nan)` in the descriptive cells.

  The readouts, the window (gens ≥ 200), the pairwise drop of undefined runs, the RNG order, the bootstrap and the verdict rules are unchanged. `b17r_score.py` differs from D1 only in the tag prefix and the output name.
- **Gate failures and the failed calibration are reported up front and honestly.** This covers b12 GC, b13 and the b15 calibration criterion, in both the epistemic box and §6b. The exploratory values are clearly labelled.

## Ranked findings

### MAJOR

**M1. "In these villages cheater detection is not merely absent; it is selected against" (§6b.4; echoed in the abstract and the §6b summary) overstates what batch 14 tested. MATERIAL (a headline claim).**
- **What was tested.** The gene adds `max(0, gr)` to refusal whenever the own decayed bad-act record is *non-zero* (`X[:,1] > 0`, `e4n_sim.py:168`).
  - Records decay geometrically (0.8 per encounter) and never reach 0. So one unfair share, ever, triggers the gene for the rest of the generation.
  - The trigger holds in a median of **79%** of GC decisions (IQR 0.65–0.83) and **68%** of RG decisions (my computation from `trig_frac`).
  - This is close to unconditional extra refusal. It is not the thresholded "known offender" detection (gn ≥ 0.5) that the paper's own detect_gap readouts use.
- **No control separates detection from refusal as such.** There is no trigger of matched frequency on irrelevant information, analogous to batch 12's fixg.
  - In RG, any refusal gene is purged whatever its information content: batch 12 P-4 gives true gossip = wrong gossip, and §5c finds refusal not selected at all.
- **The founder setup.** Founders carry gr 0.2 in 10% of agents, so the population mean starts at 0.02. Mutation (SD 0.08/generation) then dominates.
  - The inert copy reaches 0.35 (GC) and 0.26 (RG) through mutational spread alone.
  - In GC the *active* gene's mean positive part **rose** from 0.020 to 0.076, and 31 of 172 kept units ended above the founder level.
  - Negative gr has no effect, so selection only trims the positive tail. A comparison against the inert drift copy is the right null for detecting selection against *this gene*. But "purged" (which reads as eliminated) is accurate only in RG.
- **Fix:**
  - Say "a heritable gene that adds refusal whenever one's own record shows any past bad act (the trigger holds in about 70–80% of decisions) is held far below drift (GC 0.08 vs 0.35; RG 0.006 vs 0.26)".
  - Drop "cheater detection … is selected against", or limit it to this blunt rule.
  - Add that RG purges any refusal (b12 P-4, §5c).
  - Put the trigger rates and the founder/drift levels in numbers.txt.

**M2. Abstract: "heritable genes for them [refusal on gossip or own record] are purged". §6b summary: "heritable versions of both are purged (6b.2, 6b.4)". Not supported for the gossip gene in the paper's main world. MATERIAL.**
- The only *confirmatory* gossip-gene purge is RG (b12 P-3). That is a registered **secondary** prediction, in a world where refusal itself is never selected (§5c). True and wrong gossip are purged alike there (P-4 +0.000), and both arms sit at the floor (0.0055 vs 0.0054, below the founder level of 0.02). P-4 is therefore uninformative, not "no difference".
- With persistent partners, the gate failed twice. The exploratory estimates are true-gossip gene vs drift **−0.000 [−0.131, +0.131]** (b12) and **−0.084 [−0.159, −0.010]** (b13). §6b.3 itself says "at best neutral", which is not "purged".
- **Fix:**
  - Abstract: "an own-record refusal gene is held below drift in both worlds; a gossip-refusal gene is purged with random partners (where any refusal is), and is neutral to mildly costly with persistent partners (exploratory: both gates failed)".
  - In §6b.2, say that the surviving confirmatory contrasts were the registered secondaries (P-3, P-4), and that the primaries (P-1, P-2) are invalid.

**M3. "Discrimination evolves … still without gossip" (abstract), "Gossip does not help" (§6b.6) and "Discrimination rests on the partner's signal" (§6b.6) go beyond the tests. MATERIAL (abstract wording).**
- **The gossip tests are misses with wide CIs.** P-2 is +0.015 [−0.002, +0.036] and P-3 is +0.008 [−0.008, +0.025], both one-sided misses. The P-2 point estimate equals the whole evolved effect (P-1 +0.014), and both upper bounds exceed it.
  - Version 1 kept the rule "a miss means no detectable use, not proof of none" (§5). Version 2 drops it.
- **The direct question is unresolved** (exploratory, my computation). The question is whether discrimination evolves with gossip *off*:
  - rise(Boff) +0.012 [−0.001, +0.025], 31/50;
  - rise Bon − Boff +0.002 [−0.015, +0.020].
- **The cue analysis cannot carry "rests on the signal".**
  - The sig importance CI includes 0 at both generations (g100 +0.029 [−0.002, +0.066]).
  - ni is borderline (lower bound 0.00005).
  - Each population's gap is estimated from about 45 parasite rows (median 43–48 of about 1,400 rows, 3.2%), drawn from one simulated generation.
  - The stage-1 "signal" input is the last signal received from that partner, and it is 0 if the partner was never accepted. So, like ni, it largely codes familiarity.
  - Permutation importance is unreliable with correlated inputs. The analysis never checks that the rep input actually separates parasites from residents in the recorded rows, so a near-zero rep importance could mean "rep is uninformative here" rather than "rep is unused".
- **Fix:**
  - "…evolves weakly, and we detect no contribution of gossip (one-sided tests; CIs allow a gossip effect as large as the evolved effect)".
  - Describe the cue result as descriptive: "rep importance is near zero; the largest importances are on familiarity-related inputs (signal last seen, encounter count), with CIs touching 0".

**M4. "Discrimination evolves" needs its distribution and its exploratory/confirmatory gap reported. Not material to the P-1 verdict, but needed.**
- The rise is concentrated, and it partly reflects a general rise in refusal:
  - median per-population rise is +0.003;
  - the top 5 of 50 populations account for 69% of the summed rise;
  - 37 of 50 populations have an early gap below 0.01;
  - replicates disagree within a population (`_b4g20`: u1 +0.17, u2 −0.02);
  - refusal of residents also rises, 0.191 → 0.229, against parasites 0.224 → 0.277.
- The disclosed exploratory A2 run, with an identical config apart from the salt on `_b4g00..09`, rose **+0.087**, about 6× the confirmatory +0.014. That run was itself driven by 3–4 of 10 populations. §6b.6 cites [AE.A2traj.*] as "rose during calibration" without magnitudes and without this comparison; only `b18_RESULTS.md` mentions it.
- "Weakly" is fair.
- **Fix:** add one sentence: "the average rise is small and comes mostly from a few populations (median +0.003); the exploratory calibration estimate was 6× larger".

**M5. The v2 freeze-before-run order is undocumented, although the epistemic box asserts it. Not material to the numbers, but required for confirmatory status.**
- The box says that "every pre-registered piece was frozen and hashed before any of its scored runs; the timeline … is in prereg/TIMELINE.md".
- That file and `provenance/git_log_excerpt.txt` contain **no** v2 entries: no b12/b13/b14/b17/b18 freeze commits, first-run times or runner logs.
- The hashes match, but the order cannot be checked from the repository.
- **Fix:** add the v2 rows (freeze commit, first scored run, last run, host) and the runner logs, as for batches 3–9.

### MINOR

**m1. The batch 18 frozen-genome control is valid but null by construction.**
- `village()` resets records, energy and survival every generation, so nothing but the genomes carries over between generations. Bfrz rise is +0.0001 [−0.0023, +0.0024].
- P-1 is therefore essentially P-4. "Separates evolution from changes in village state" claims more than it does: there is no between-generation village state.
- Also, the "early" window (gens 0–9) already contains 9 generations of evolution. Early Bon − Bfrz is +0.0054 [+0.0005, +0.011], so "rise" is slightly conservative.
- **Fix:** say "guards against drift in the random stream and regression artefacts".

**m2. Batch 17 interaction: say what it bounds.**
- By design it was underpowered: approximate 80%-power MDE ≈ 0.085, about 78% of P − PI.
- The realised CI is still informative, because the estimate fell on the other side of zero. The upper bound is +0.020 in b17 (mediation ≤ about 18% of the 0.109 effect) and +0.045 in b17r.
- With theft off, INV_FREE still raises end survival from 0.68 to 1.00, so the theft-off contrast still carries the other parts of the bundle.
- "Not a side effect of theft" is supported.
- **Fix:** report the bound instead of a bare "miss", and mark P-1..P-3 as the primaries in the table (P-3 was a primary and missed).

**m3. "Both parts of the energy link lower sharing on their own" (§6b.5, §7 pointer, abstract): the cost part is confounded with theft.**
- Pcost raises theft from 0.10 to 0.61 and survival from 0.58 to 0.97. Only the full bundle was crossed with NOSTEAL; the cost component was not.
- The cap result (theft 0.16) is the cleaner one.
- **Fix:** qualify the statement.

**m4. §6b intro: "Every batch registers a manipulation check … run on a smoke test before freezing." Not true for batch 12.**
- Batch 12's check (A1) was written after the freeze and after all GC runs had finished. Its 2% tolerance was set after the identical population had been seen, and there was no smoke run.
- Also, [Y.mancheck] reports `passed: true`. What "FAILED" in §6b.2 is the lead's A2 condition (verify the capping explanation).
- **Fix:** reword both places.

**m5. The abstract's v2 paragraph mixes exploratory and confirmatory results without labels.** "Refusal rules planted … do not pay" comes from batch 11, which is exploratory. **Fix:** label it.

**m6. Version 1 text made stale by version 2.**
- §5 positive control: "it does not test whether selection would favour a gossip rule (no invasion test was run)". Batch 11 and batch 12 now do.
- §5 "Untested candidates (… refusing forfeits a hunt that needs two)". This is now partly addressed by b11/b14.
- §7 first bullet: "reachable but was not selected". Version 2 shows a blunt version is selected *against*.
- "Nothing in §§3–6 changes" is true for the results, but these sentences need a pointer to §6b.

**m7. Batch 15 → 18 path.**
- The b15 criterion said that if no setting qualified, "the grid is extended (more parasites or theft), not the criterion". A2 instead changed the starting state, and batch 18 then ran by the lead's decision without the precondition being met.
- The paper reports the failure up front, which is good.
- **Fix:** add half a sentence saying batch 18 ran without its registered precondition.

### NITS

- **n1.** [AE.A2.\*.own.s0.2]: the wildcard spans two key levels (setting.generation). The keys exist, and their range of −0.584 to −0.819 supports "−0.58 to −0.82".
- **n2.** Unlabelled numbers in §6b:
  - "38 of 411,076" (the label [Y.clipcheck.GCg] exists but is not cited);
  - b13 trigger rates "1.5e-3 and 1.9e-3" (not in numbers.txt; I get 1.53e-3 and 1.87e-3);
  - "from scratch, free-riding parasites stop cooperation" ([AE.A.\*] exists but is not cited);
  - the batch 14 trigger rates and founder/drift levels, which M1 needs.

  Everything else in §6b and the abstract line is labelled. All 43 labels exist in numbers.txt and support their numbers.
- **n3.** Rounding in the results notes (the paper itself is correct): `b17_RESULTS.md` gives the P-6 lower bound as −0.143 (true −0.1425); `b13_RESULTS.md` gives the P-1 lower bound as +0.148 (true +0.1475).
- **n4.** Batch 17r ran on nucbox. The git log itself notes that BLAS kernels differ across AMD hosts, and e4m was never byte-checked there. This is harmless, since it is an exploratory replicate on new seeds, but the note's justification should be dropped.
- **n5.** The README should say that the prereg hashes are over LF-normalised text, because a Windows checkout fails a naive `sha256sum -c`.

## Do the version 2 results contradict version 1?

No version 1 claim (title, abstract, §§3–7) is contradicted:
- Batch 17 replicates ST-3 (+0.109) and ST-2 (P − PN −0.058; PN higher again).
- Batch 18 concerns refusal of exploitative parasites in a different world. It does not touch "sharing depends on the link, not on detection" or the G-1/F-1 gossip nulls, and it is consistent with them.

The stale sentences in m6 need pointers.

## Overall verdict

The arithmetic is clean:
- every v2 number re-derives exactly from the shipped logs (0 mismatches);
- the gates reproduce, the configs match the registrations, and the hashes match;
- deviation D1 is definition-neutral;
- the b12 GC, b13 and b15 failures are disclosed honestly and early.

**There are MATERIAL problems, all of wording, not data:**
- **M1:** "cheater detection is selected against" generalises from a blunt any-record refusal gene with no matched control;
- **M2:** "heritable genes for them are purged" is not supported for the gossip gene with persistent partners;
- **M3:** "still without gossip" and "rests on the signal" turn non-significant tests and noisy importances into positive claims.

These would change claims in the abstract and §6b, though not any registered verdict. M5 (no v2 timeline or provenance) must also be fixed before the confirmatory labels can be checked.

**Version 2 is not ready to publish as written.** It becomes ready after the text changes for M1–M5 and m1–m7 and the v2 TIMELINE/provenance rows. No new simulation is needed.
