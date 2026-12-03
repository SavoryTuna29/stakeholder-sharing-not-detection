# Red-team review, paper 7 version 2, pass 2 (final)

**Scope:** what version 2 adds. That is §6b, the "Version 2" block of the abstract, the version 2 bullet of the epistemic box, the pointers in §5 and §7, `prereg/TIMELINE.md` (version 2 section), `prereg/runner_logs_v2/`, `repro/analysis/p7v2_extra.py` and the README/.gitattributes changes. I checked these against the first v2 review (`reviews/review_v2_1_draft7.md`) and the responses (`reviews/responses_v2_1.md`).

**Method.** All runs were done from a scratch copy of `repro/` with no `sim/` directory.
- I ran the frozen scorers b12, b13, b14, b17_d1, b17r and b18, plus `mancheck.py` on all six specs and `analysis/p7v2_extra.py`.
- I wrote three helper scripts of my own, kept next to this file. None imports a scorer or a simulator.
  - `spotcheck.py`: 20 values re-derived from the raw logs.
  - `labels.py`: checks every bracketed label in the v2 text.
  - `hashcheck.py`: checks the v2 hash files.
- `trigcheck.py` adds the batch 13 trigger rates by arm.
- No simulator was run, and `./repo` was not modified.

**Disclosure.** I once ran `python b18_cues_score.py --help` in the scratch copy to read its usage, before I remembered that this script is on the excluded list. argparse printed the usage and exited. The script calls `b18_cues.py` only inside `main()`, after argument parsing, and the scratch copy contains no `sim/`. So no simulator code ran, and none of its output is used here.

## What checks out

- **Labels.** All 56 distinct bracketed labels in the v2 text exist in `repro/numbers.txt`. Wildcards and parent labels expand to real subkeys. Each supports its number, with the exceptions listed under m1, m6 and the nits.
- **Independent spot checks** (my own aggregation from `log.csv` and `invasion.json`): 20 of 20 match numbers.txt to 5 decimals.
  - Batch 14: GCown and GCinert cells (with the registered exclusion, 8 units), and the P-1 mean.
  - Batch 12: the RGg and RGinert cells.
  - Batch 17: ret.P, steal.Pcost, steal.Pcap, alive.Pns and alive.PIns.
  - Batch 18: early.Bon, late.Bon, the P-1 mean, the median rise, the top-5 share, and 37 of 50 populations with an early gap below 0.01.
  - Both `AG.b13.fail_trig` rates.
  - `AF.files_identical`: 54 of 54 byte-identical, checked by direct byte comparison.
  - `W.b11_GC_s0.5`.
- **Scorers and gates.** Every verdict and cell reproduces exactly: b12, b13, b14, b17 (D1), b17r and b18. `mancheck` gives b12 PASSED, b13 FAILED, b14 PASSED, b17 PASSED, b17r PASSED and b18 PASSED, as the paper says.
- **TIMELINE vs runner logs.** Every first-start and last-done time in the version 2 table matches the shipped logs: b11 23:17:27–23:23:02; b12 23:54:26/27, 23:58:45 (GC) and 00:40:17 (RG); b13 00:48:51–02:14:47; b14 01:38:31–02:31:34; b15 02:15:57–03:06:15; b17 03:11:59–03:47:04; b18 03:47:23–04:48:48; b17r 04:00:55–04:35:15; b12x 04:49:51–05:16:55.
  - For the msi and nucbox batches, the first job checks out exactly the freeze commit named in TIMELINE: a897426, a3a4c2d, 643201f, 78d6621, 39f41fb, c127684 and 2024bde.
  - Every first scored run starts after its freeze time.
- **Hashes.** All 39 entries in `b12/b13/b14/b17/b18_*.sha256` match the shipped files up to line endings. See m2 for the line-ending detail.
- **Batch 18 populations.** The confirmatory runs use `_b4g10.._b4g59` and A2 used `_b4g00.._b4g09`. So "the exploratory calibration estimate on other populations" is correct.

---

## Task 1: are the first v2 review's items implemented?

| Item | Status | Note |
|---|---|---|
| M1 batch 14 blunt rule | **Done**, one label error | Trigger rates, the missing matched control, "held far below drift", the scope limited to this rule, and "RG purges any refusal" are all in place. The GC founder and drift levels cite the wrong labels (m1). |
| M2 gossip gene by world | **Done** | Abstract, 6b.2 and summary are all correct. But see **A2**: the persistent-partner true/wrong gossip contrast is confounded with trigger frequency. |
| M3 gossip in b18, cue analysis | **Done** | |
| M4 distribution, 6× calibration | **Done** | |
| M5 v2 TIMELINE and runner logs | **Done**, with a residual (m5) | `git_log_excerpt.txt` still has no v2 commits. |
| m1 frozen control | **Done** | |
| m2 interaction bound, primaries | **Done** | The b17r bound is not mentioned (nit). |
| m3 cost part confounded with theft | **Partly** | Fixed in the §6b.5 body and the abstract. The §6b summary and the §7 pointer are still unqualified (m3). |
| m4 b12 manipulation check | **Done** | |
| m5 labels in the abstract | **Partly** | The abstract's last bullet is unlabelled and its "that last result" now points to the wrong item (m4). |
| m6 stale v1 sentences | **Done** | §5 positive control, §5 "Why…", §7 first bullet. |
| m7 b15 → b18 path | **Fixed wrongly** | "Ran without its registered precondition" was added. But the new sentence "the registered fallback (more parasites or theft) did not help" is false (**A1**). |
| n1 | Kept, which is fine | |
| n2 labels | **Mostly done** | The new labels exist. "0.006" is still unlabelled twice, and [AE.A.*] does not support the sentence it is attached to (m6). |
| n3 | Left, as stated | |
| n4 b17r host note | **Done** | |
| n5 README hashes and line endings | **Fixed wrongly** | Following the README instruction fails for 17 of 39 entries (m2). |

---

## Ranked findings

### MAJOR

**A1. §6b.6: "the registered fallback (more parasites or theft) did not help". The fallback was never run. MATERIAL: it misreports a protocol deviation.**
- **Location:** §6b.6, second sub-bullet under "The registered calibration criterion FAILED".
- **What the registration says.** `prereg/b15_cheats_pay.md` says: "If none qualifies, the grid is extended (more parasites or theft), not the criterion."
- **What was actually run:**
  - The Stage A grid had PARA_N {10, 20} and PARA_STEAL {0.5, 2.0} (`b15_cal_settings.json`, `b15cal_queue_msi.json`, 16 jobs).
  - The only later runs are Stage A2 and A2b (`b15calA2*_queue_msi.json`). They use PARA_N {5→20, 10} and PARA_STEAL {0.5, 1.0}: no more parasites than Stage A, and less theft. Their only change is the starting state (`INIT_GLOB` = batch 4 populations).
  - The runner logs (`b15cal*_msi_pool.out`) contain nothing else.
  - The b15 note itself calls A2 a replacement of "from scratch", not an extension of the grid.
- **Why it matters.** The first review's m7 asked the authors to disclose exactly this departure. The text now says the opposite, that the fallback was tried. The sentence order ("fallback did not help; the starting state was then changed") makes it worse. This is a factual error in the disclosure that the epistemic box relies on.
- **Fix:** "The registered fallback (extend the grid to more parasites or theft) was not run. Instead the starting state was changed to established villages (a departure from the registration)…" The version 2 bullet of the epistemic box should name this departure as well.

**A2. With persistent partners, the gossip-gene contrasts (6b.2/6b.3, P-1 "true vs wrong gossip"; "one acting on wrong gossip is clearly purged") are confounded with trigger frequency, the same flaw M1 found in batch 14. This caveat is missing. MATERIAL for the §6b.3 interpretation, though not for the abstract as worded.**
- **Evidence** (`trigcheck.py`; batch 13 `trig_frac`, mean over generations, 180 units per arm):
  - The true-gossip gene (GCg) acts in a median **3.9%** of decisions (IQR 2.3–6.8%).
  - The fixed-wrong-gossip gene (GCfixg) acts in a median **54.8%** (IQR 37.9–66.7%), about 14× as often.
- **Consequences:**
  - The wrong-gossip gene is close to an unconditional refusal gene, like the any-record gene of batch 14 (68–79%). The true-gossip gene is rarely expressed.
  - "True gossip neutral, wrong gossip purged" (P-1 +0.22/+0.21) is therefore what a single rule predicts: the cost of the gene grows with how often it adds refusal, whatever the gossip says. The same rule fits the batch 14 result.
  - The registered meaning of P-1 ("the gene spreads more when gossip is informative") cannot be read off this design.
  - The §6b.3 sentence "a gene acting on true gossip is neutral to mildly costly, and one acting on wrong gossip is clearly purged" invites the reading that content matters.
- **Fix:**
  - Add the two trigger rates to numbers.txt (e.g. `AG.b13.trig.GCg` and `AG.b13.trig.GCfixg`) and to §6b.3.
  - Say that the true/wrong difference is confounded with how often each gene acts. A true-gossip gene that acts in about 4% of decisions is expected to be near-neutral.
  - Optionally note in §6b.4 that the pattern across batches 12–14 fits "cost scales with trigger frequency" as well as the bad-act-record explanation given there.

### MINOR

**m1. §6b.4: the GC founder and drift levels cite labels that do not hold those numbers.**
- "against an inert level of 0.35 [AG.b14.gr.GC.inert]": that label is **0.340**.
- "rose … to about 0.08 [AG.b14.gr.GC.own]": that label is **0.087**, which rounds to 0.09.
- The printed values match the scorer cells instead: `AA.cells.GCinert` 0.349 and `AA.cells.GCown` 0.076. Those are over kept units, per population. The AG values average all 180 units, including the 8 excluded near-total refusers.
- RG (0.26, 0.006) agrees under both definitions.
- **Fix:** cite `AA.cells.GCinert` and `AA.cells.GCown` (and `AA.cells.RGown` for "fell to 0.006"), or print 0.34 and 0.09.

**m2. README hash note (the n5 fix) is wrong for the shipped tree.**
- The README says that `.gitattributes` keeps the hashed bytes and to "compare hashes over LF-normalised text".
- In the shipped files:
  - 22 of 39 entries match raw (all the .md files, the scorers and the sims);
  - **17 of 39 match neither raw nor LF-normalised**: `mancheck.py`, every `mancheck_b1x*.json` and every `runs/b1x_queue_*.json`. They match only after LF→CRLF conversion.
- So those files were hashed with CRLF and are now shipped with LF. The first review saw the opposite pattern, so the line endings were re-normalised when `.gitattributes` was added.
- The content is equivalent, but a reader following the README gets 17 failures.
- **Fix:** ship the original bytes, or say which files were hashed with CRLF and ship a check script that normalises in both directions.

**m3. "Both energy channels lower it" (§6b summary) and "both its cost and its cap components lower sharing" (§7 pointer) drop the m3 qualification.** The cost part's effect is not separated from theft: theft 0.10 → 0.61, survival 0.58 → 0.97, and it was not crossed with NOSTEAL.
- Also, "theft is barely changed" for Pcap overstates the case. Theft goes 0.10 → 0.16 (+50%) and survival 0.58 → 0.50 [AB.cells.steal.Pcap, AB.cells.alive.Pcap]. "Changed much less" would be accurate.
- **Fix:** add "(the cost part not separated from theft)" in both places.

**m4. Abstract, last bullet.**
- "A planted-rule invasion criterion … FAILED. That last result is from established villages, not from scratch."
- After the reordering, "that last result" refers to the failed criterion. That criterion failed both from scratch and in established villages. The intended referent is the batch 18 discrimination result.
- The bullet also carries no exploratory/confirmatory label (m5 of the first review).
- **Fix:** move the "established villages, not from scratch" clause onto the batch 18 bullet. Label the failure "(exploratory calibration; batch 18 ran without this precondition)".

**m5. Provenance residual (M5).**
- `prereg/provenance/git_log_excerpt.txt` stops at batch 9. None of the v2 freeze commits (a897426, a3a4c2d, a20f3ff, 643201f, 78d6621, 39f41fb, c127684, 2024bde) appear with their times.
- The freeze **times** in TIMELINE therefore rest on the authors' word. The msi pool logs only show that each freeze commit existed when its first job checked it out.
- For the PIT batches (b12 GC, b14), the runner logs record no commit at all.
- **Fix:** append the v2 commit lines to the excerpt.

**m6. "From scratch, free-riding parasites stop cooperation from forming at all [AE.A.*]".**
- `AE.A.*` contains only invasion effects. The evidence for collapse (resident fitness about 0.28, refusal about 90%) is only in `b15_cheats_pay.md` and is not in numbers.txt.
- **Fix:** add a label, or cite the note.

**m7. Batch 15 "registered" criterion and note timing.**
- `b15_cheats_pay.md` has no hash file. It is a note committed 3 s before the calibration runs (643201f), and later sections were appended to it.
- Its opening paragraph, under the header "note written 02:15:54", already states batch 14's result ("a detection gene is not favoured"). At that time only 8 of 56 b14 jobs had finished (`pit_b14.out`/`pit_b14b.out`), 16 min before b14 was scored.
- Either interim b14 logs were looked at, or the text was edited after its header time. Neither changes batch 14, whose analysis was frozen.
- **Fix:** in the box and in §6b.6, call it "a criterion stated in a committed, unhashed note before the calibration runs". Mention the edit or timing in TIMELINE.

**m8. Calibration gossip-rule results omitted.**
- Two calibration cells have a planted **gossip** rule with a CI above 0:
  - `AE.A.p20s05d06.gossip.s0.05` +0.088 [+0.0005, +0.211];
  - `AE.A2.A2p10s05.g0.gossip.s0.2` +0.100 [+0.003, +0.208].
- The b15 note reports both and treats them as multiple-testing noise (2 of 48 cells), which is reasonable.
- Given the title ("free gossip shows no detectable use") and 6b.1's "does not pay", the paper should mention them in a clause.

**m9. Front matter and README not updated for v2.**
- The epistemic box still says the paper was "red-teamed twice … on draft 2 and draft 5" and gives "30–60 seeds per arm". Version 2 has 100 per arm in RG, and 172 units.
- The README describes only Studies 1–3. It does not list `e4i–e4n_sim.py`, batches 11–18, `runner_logs_v2/`, `p7v2_extra.py` or the v2 review and responses.
- The host names in TIMELINE (PIT, msi, nucbox) are not mapped to the paper's amd-3 and intel-1 in the v2 section. Only line 9 of TIMELINE gives msi = intel-1.

**m10. 6b.2: "the gossip input was non-zero in 38 of 411,076 decisions [Y.clipcheck.GCg]" needs "in the one byte-identical population (_b4g56)".** As written, it reads as if gossip were nearly absent everywhere. Across populations the true-gossip trigger has a median of 3.9% (see A2).

### NITS

- The version line says "2 (draft 7)", but the responses describe draft 8.
- "The gap goes 0.034 → 0.048": `AD.cells.early.Bon` = 0.03346, which rounds to **0.033**. The results note has the same rounding.
- "0.006" (6b.2 floor; 6b.4 "fell to 0.006") is unlabelled. `Y.cells.RGg` and `AA.cells.RGown` exist.
- 6b.5 says the replicate "gives the same pattern [AC.contrasts.*]". That is true for the verdicts. But the b17r interaction upper bound is +0.045, about 40% of its 0.114 effect, so the "under a fifth" bound does not replicate. Say so.
- `AG.b18.early_Bon_minus_Bfrz` (+0.0054 [+0.0006, +0.011]) is computed but never cited. The first review's point that the early window already contains 9 generations of evolution (so "rise" is conservative) is still missing. This is optional.
- The frozen results notes keep superseded wording:
  - `b14_RESULTS.md`: "purged"; "cheater detection … selected against";
  - `b18_RESULTS.md`: "gossip does not help"; "rests mostly on the partner's signal".

  One line in `prereg/README.md` saying the paper's text supersedes the results notes' readings would cover this.

---

## Task 2: whole-text read (abstract, box, §6b, v1 consistency)

- No version 1 claim is contradicted. Batch 17 replicates ST-3 and ST-2, and batch 18 is consistent with the G-1/F-1 nulls.
- The abstract, box and §6b now agree on which results are confirmatory and which are exploratory. The exceptions are the abstract's last bullet (m4) and the fallback misstatement (A1).
- The remaining interpretive gap is A2. The persistent-partner gossip-gene result is explained by trigger frequency at least as well as by gossip content, and the text does not say so.
- The batch 18 wording ("weak and uneven", "no detectable help from gossip", descriptive cue analysis) is now proportionate to the evidence.

## Task 4: provenance summary

- **TIMELINE rows:** all consistent with the runner logs.
- **Freeze commits:** confirmed at checkout for the msi and nucbox batches. Freeze times are not independently verifiable (m5).
- **Hashes:** 39 of 39 match in content, but 17 match only with CRLF (m2).

---

## Verdict

The numbers are clean:
- 20 of 20 independent spot checks match;
- every scorer verdict and every gate reproduces;
- all labels exist;
- the timeline agrees with the runner logs.

Most first-round items are correctly implemented. **Two MATERIAL problems remain, both text-only:**
1. **A1:** §6b.6 states that the registered fallback was tried and failed, but it was never run. This misreports a protocol deviation.
2. **A2:** the persistent-partner true- vs wrong-gossip gene contrast is confounded with a 14-fold difference in how often the gene acts (median 3.9% vs 54.8%). §6b.3's reading needs that caveat, as M1 required for batch 14.

**Version 2 is not ready to publish as written.** It becomes ready after:
- fixing A1 and A2 (a few sentences, plus two numbers.txt entries);
- fixing the minor items, ideally m1–m4, the README hash instruction and the v2 git-log lines.

No new simulation is needed.
