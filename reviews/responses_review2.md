# Responses to red-team review 2 (draft 5 -> draft 6, 2026-12-02)

Review 2 re-derived every number and every registered verdict from the raw data and found no mismatch. It found two
material wording problems (M1, M2/M3), no verdict change. All are text fixes; no new runs.

| Item | Response |
|---|---|
| M1 §5c cannot test redundancy | Agreed. §5c now says the test is uninformative: refusal is not selected in link-cut, random-partner villages (1.3-1.7% in every arm; rep_gap slightly negative in all three, now reported), so a miss cannot separate redundancy from "refusal does not pay". The registered reading ("redundancy unlikely") is explicitly not adopted. The abstract no longer counts §5c as a third confirmation; the "why unused" paragraph lists redundancy as untested again. |
| M2 categorical headline | Title now "free gossip shows no detectable use for refusing cheats"; the abstract and §5 say "no detectable use", give the bounds excluded (G-1 +0.006, F-1 +0.013 on the rep_gap scale), note the tests were one-sided, and state that GC genomes carry a small positive gossip weight. The post hoc pooled on-vs-off contrast (G-2 + F-3, 120 seeds) is reported: +0.008 [−0.000, +0.017] [V.pooled_GC_minus_GN_rep_G2_F3]. |
| M3 positive control's reach | Reworded: in fixed final genomes a planted 5-point rule moves the contrast by about +0.05; G-1's bound suggests no rule of that size evolved, if the evolved regimes share the baseline (not checkable). n = 56 of 60 stated; 4 generations per seed stated; the control covers G-1's redrawn shuffle only; no invasion test was run (stated). |
| m1 manipulation check near-tautological | Stated: under INV_FREE a near-zero gap holds by construction; the check verifies the code path, not the whole stakeholder loop. Medians and ranges reported [M.*.fb_gap_median, M.*.range]. |
| m2 badrep_frac wording, unreported cells | Fixed: "partners who are not known offenders to the focal agent". Negative rep_gap cells and the registered X-ret (RG − RN +0.020 [−0.007, +0.047]) reported. |
| m3 provenance | Shipped: runner logs and a git log excerpt in `prereg/provenance/`, `repro/runs/b4_queue.json` and `repro/b3_queue.py` (both match their registered hashes). TIMELINE's §5b replicate row now cites its own commit (a4d8cda, 21:34:32). |
| m4 status box / stale responses | The status box names both reviews by file; `responses_review1.md` has a note marking its superseded rows. This file is the change log for drafts 5 to 6. |
| m5 stale counts and framing | Title subtitle "an exploratory study and pre-registered tests"; README counts updated; the status box lists every pre-registered piece; §2 lists e4h and e3d; the literature check no longer claims to separate survival from hunting capacity. |
| m6 labels | "survival 0.55-0.79" cites X.pilot.*; the abstract's 0.21 → 0.11 and 0.25 → 0.11 carry cell labels. |
| m7 two "frozen" ST-7 CIs | The p7_review key is renamed (`this_script_seed12345`); the paper quotes the frozen scorer's F.PC_minus_RC_ret. |
| Nits | Verdict case unified to MISS; the registered X-steal of §5b reported; posctl run time made consistent (about 30 s); "0.033" in §4; PDF rebuilt. The duplicated "Adapted from" in b9_score.py's docstring is left as is, because that file is hashed in its registration. |
