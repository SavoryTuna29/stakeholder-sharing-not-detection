# Batch 12x: cross-class byte replicate of batch 12 GC on msi (exploratory; note written 2026-12-03 04:49:47, before running)
- The 18 batch 12 GC jobs (PIT, amd-3) are re-run on msi (intel-1) with identical arguments, except INIT_GLOB, which
  points at msi's copy of the same genomes (sha256 over all 60 files matches; b13 prereg).
- Outputs go to <out>_msi.
- Check: every per-population log.csv, test.csv and test_summary.csv is byte-identical to the PIT original, as
  for e3c/e4g/e4h (paper 7 §6).
- Not scored; this supports paper 7 v2's cross-class statement.

## Result (2026-12-03 05:17:12)
- **Byte-identical:** the merged log.csv, test.csv and test_summary.csv of all 18 jobs (60 GC populations × 3
  arms) are identical between msi (intel-1) and PIT (amd-3): 54 of 54 files.
- e4i therefore joins e3c, e4g and e4h as class-independent.
- The per-population dirs were not fetched (the pool fetches those only for e4j and later). The merged files contain
  every population's rows.
