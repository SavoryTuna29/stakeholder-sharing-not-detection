# Sharing between persistent partners depends on a bundled stakeholder link, not on cheater detection, and free gossip shows no detectable use for refusing cheats

Paper, data, code, pre-registrations and reviews for a small artificial-life simulation study (one exploratory study, two
pre-registered confirmatory studies, three further pre-registered tests, and exploratory checks).

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle).
**License:** CC BY 4.0 (`LICENSE`). **Status:** AI-generated, partly pre-registered, internally red-teamed, not
peer-reviewed. Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used.

- `paper.md` / `paper.pdf`: the paper. `figs/`: its figures.
- `repro/sim/`: `e3b_sim.py` (Study 1), `e3c_sim.py` (Study 2, = e3b_sim plus two switches), `e4g_sim.py` (Study 3, =
  e3c_sim plus a gossip switch and readouts), `e4h_sim.py` (§5b and §5c, = e4g_sim plus the partner-fixed shuffle) and
  `e3d_sim.py` (the §4 manipulation check, = e3c_sim plus logged feedback readouts), with unit tests.
- `repro/runs/j2live/`: job outputs (`log.csv`, `test.csv`, `test_summary.csv`, `config.json`; one row block per seed
  tag) for Study 1 (`e3b_*`, `e3b5_*`), Study 2 (`e3c_*_b3s*`), the ST-7 addendum (`e3c_*_b3a*`), the manipulation check
  (`e3d_*`), Study 3 (`e4g_*`), §5b (`e4h_*_b7g*`) and §5c (`e4h_*_b9g*`). `repro/runs/amd3_replicate/` and
  `repro/runs/intel1_replicate/`: the exploratory cross-class replicates (§6). `repro/runs/pilot/`: the calibration and pilot runs
  (throwaway seeds, excluded from every result).
- `repro/`: the frozen scorers (`b2_score.py` + `score_guard.py`, the dated deviation wrapper `b2_score_d1.py`,
  `b3_score.py` + `readout_guard.py`, `b4_score.py`, `b7_score.py`, `b9_score.py`, `b3a_score.py`), `analysis/` (post hoc: `p7_extra.py`; after review 1:
  `p7_review.py`, and `p7_posctl.py`, a positive control that runs the village for about 30 s) and
  `reproduce_numbers.py`. `repro/runs/e4g_final_genomes.npz`: the final Study 3 genomes (for the probe and the control).
- `prereg/`: the pre-registrations with hash files, `provenance/` (runner logs and a git log excerpt) (batches 2, 3, 4, 7, 9 and the ST-7 addendum), the notes for the
  exploratory batch 8 and the replicates, `TIMELINE.md` (commit and runner times; corrects wrong
  time labels inside the frozen files), the E3b calibration record, deviations, and the results notes
  written at scoring.
- `reviews/`: literature check, the two red-team reviews (draft 2 and the final draft) with re-derivation scripts, and
  our responses.

```
cd repro
python reproduce_numbers.py --figs > numbers_check.txt
```

**Hashes and line endings.** The `.sha256` files in `prereg/` were computed on the authors' Windows machine, some over
CRLF files. A checkout may change line endings, so `repro/reproduce_numbers.py` accepts a file if its raw,
LF-normalised or CRLF bytes match the registered hash, and records the matching form in `C.sha.*.match`. Do the same
if you check hashes by hand.

**Version 2 (§6b; 2026-12-03).**
- Simulators `repro/sim/e4i_sim.py` … `e4n_sim.py`.
- Scorers `repro/b12_score.py` … `b18_score.py`, the cue analysis `b18_cues*.py` and the manipulation check
  `mancheck.py`.
- Post-scoring scripts `repro/analysis/b11_invasion.py`, `b12_clipcheck.py`, `b12_gc_explore.py`, `b15_invasion.py`
  and `p7v2_extra.py`.
- Run outputs under `repro/runs/` (j2live `e4i_*` … `e4n_*`, `b11/`, the b15 invasion outputs) and the
  generation-300 genomes in `repro/runs/init/`.
- Pre-registrations, deviations, results notes and manipulation-check specs in `prereg/` (batches 11–18, 12x, 17r).
- The version 2 timeline in `prereg/TIMELINE.md`, the runner logs in `prereg/runner_logs_v2/` and the commit lines
  in `prereg/provenance/git_log_excerpt.txt`.
- Reviews `reviews/review_v2_*` with responses.
- Host names in the version 2 files: PIT = amd-3, msi = intel-1, nucbox = amd-1.
