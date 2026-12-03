# Batch 17: deviations

## D1. Scorer crash on the registered undefined state (added 2026-12-03 03:47:36, before any score was seen)
The frozen b17_score.py stopped with a KeyError before printing any output.
- **Cause:** readout_guard.require removes the readout key from runs in the registered undefined state (a window
  with no share). Cells.vals() then indexed that key without checking that it exists.
- Batch 12's scorer had the check (`k in v`); it was dropped when b17_score.py was written. The 6-generation smoke
  had no undefined run, so the dry run did not reach this path.
- **Fix:** b17_score_d1.py = b17_score.py plus that condition in vals() and the same guard (missing = NaN) in the descriptive cells summary, which hit the same KeyError on the first fixed run (still no output printed). Readouts, contrasts, the undefined
  rule, bootstrap and verdict rules are unchanged; a run in the undefined state is dropped from the contrasts that
  need it, exactly as registered.
- Same latent bug in batch 18's scorer? Checked: b18_score.py passes copies to require() and reads from the
  originals, so it is not affected.
