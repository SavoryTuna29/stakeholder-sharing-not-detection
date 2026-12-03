# Pre-registrations
- `b2_batch2.md` + `b2_batch2.sha256`: batch 2, frozen 2026-12-02 (code commit 26725ee, frozen at ddd80a8). Study 1
  is its E3b part (section 3), EXPLORATORY because the calibration in `b2_e3b_calibration.md` failed before the
  main runs. E1b (section 2) is a different paper.
- `b2_deviations.md`: D1, the undefined-readout exclusion used by `repro/b2_score_d1.py`.
- `b3_stakeholder.md` + `b3_stakeholder.sha256`: batch 3, frozen 2026-12-02 (68f8893) before any of its runs.
- `b4_gossip.md` + `b4_gossip.sha256`: batch 4 (Study 3), frozen at c7b042f before any of its runs.
- `b2_RESULTS.md`, `b3_RESULTS.md`, `b4_RESULTS.md`: the results notes written at scoring (the b2 note also covers E1b).
- `TIMELINE.md`: when each study was declared, frozen, run and scored, from commit times and runner logs. Several time
  labels written inside the frozen files are wrong; this file corrects them.

The frozen files keep the original machine names: `msi` is intel-1, `nucbox` and `laptop` are amd-1 and amd-2, and
`PIT` is amd-3 (Ryzen 7 9800X3D); it ran all of Study 3 and the exploratory Study 2 replicate (§6; b3x_amd_replicate.md: planned for amd-1, moved to amd-3 before launch). Its job runner passed the last argument with a trailing carriage return (config.json records PERSIST=1 followed by a CR character), which the numeric parse strips; the outputs are byte-identical. Internal paths and document names in the frozen files (e.g. GI_EXPERIMENTS,
fleet/...) refer to the authors' private research workspace.

Added with draft 5: `b7_fixed_shuffle.*` + `b7_RESULTS.md` (§5b), `b3a_st7_addendum.*` + `b3a_RESULTS.md` (ST-7
addendum), `b9_random_partner_gossip.*` + `b9_RESULTS.md` (§5c), `b8_feedback_check.md` (§4 manipulation check,
exploratory) and `b4x_msi_replicate.md` (§6 Intel replicates, exploratory). All of these ran on amd-3 (PIT) except the
Intel replicates (intel-1).

Version 2 note: the results notes (`b1x_RESULTS.md`) are dated scoring records. Where their readings are stronger
than the paper's §6b (e.g. batch 14 "purged", "cheater detection selected against"; batch 18 "gossip does not help",
"rests on the signal"), the paper's text, as revised after reviews v2-1 and v2-2, supersedes them.
