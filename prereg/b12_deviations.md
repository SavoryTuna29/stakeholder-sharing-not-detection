# Batch 12: deviations and addenda

## A1. Registered manipulation check (added 2026-12-03 00:00:06, before any scoring; lead's structural fix after batch 10)

Gate before `b12_score.py`: `python mancheck.py designs/mancheck_b12.json` must print MANIPULATION CHECK PASSED.
If it fails, batch 12 is reported as invalid for the failing contrast, and the scorer is not run for it.
- Fields: GR_GENE True in all six arms; GR_INERT True only in the inert arms; GOSSIP_MODE 3 in fixg, 0 elsewhere,
  read from every population's config.json ("consts").
- Differ: per population, g vs inert and g vs fixg log.csv must not be byte-identical.

**Disclosure:** this addendum was written AFTER the check was first run on the 60 finished GC populations (all
GC jobs on PIT were done; no score was computed). All fields passed. 1 of 60 GC populations
(e4i_GC*_b12GC5/_b4g56) is byte-identical across all three arms. Its refusal is near-saturated from generation 0
(min refuse 0.978 over 100 generations; the only GC population above 0.95), so the likely reason is that
`REF += gr` is clipped at 1 and the gene cannot act. That reason is plausible, not proven. Registered handling:
- GC contrasts may have at most 2% identical pairs (i.e. this one population).
- RG stays strict (0%), set before any RG population was checked.
- The population STAYS in the scorer as frozen (no exclusion). It adds 0 to the g−inert and g−fixg contrasts, which
  biases toward the null.

## A2. Clipping check for _b4g56 (added 2026-12-03 00:02:07, before any scoring; lead's conditions 12-03)

Lead's conditions for keeping the GC 2% tolerance:
1. State plainly that the GC gate was written after inspecting the finished populations (not scores).
2. Verify the clipping explanation directly; if it is not clipping, GC is invalid.
3. Report every GC result with and without _b4g56.

`b12_clipcheck.py` re-ran _b4g56 with the frozen e4i_sim.py and the shipped settings. Both re-run logs are
byte-identical to the shipped ones. policy() was wrapped to count the rows where the gene fires:

| arm / tag | policy rows | gossip input ≠ 0 | input < 0 | gene active (gr > 0) | REF actually changed | min base REF when active |
|---|---|---|---|---|---|---|
| GCg _b4g56 | 411,076 | 38 | 12 | 2 | 2 | 0.882 |
| GCfixg _b4g56 | 411,076 | 34 | 22 | 4 | 4 | 0.902 |
| GCg _b4g55 (comparison) | 532,664 | 58,008 | 38,216 | 14,062 | 14,062 | 0.001 |

**The clipping explanation is FALSE.**
- Where the gene fired, it was not clipped: base REF was 0.88–0.90, and the gene raised it by up to 0.12.
- The real cause is that the trigger is almost absent. This population refuses nearly every encounter, so there are
  almost no bad acts to gossip about: the gossip input is non-zero in 38 of 411,076 rows. The gene changed REF in
  only 2 rows (4 in fixg), and none of those changes flipped a sampled decision. So the outputs are identical.
- This still shows the manipulation reaches the sim; no bug. But under condition 2, **GC is INVALID for the gate.**
  The GC contrasts will not be reported as confirmatory unless the lead revises that rule.
- RG is unaffected: strict, as registered.

## A3. Lead's decision (recorded 2026-12-03 00:02:36, before any scoring)

- **GC is INVALID as the confirmatory result.** The registered condition failed. Changing the rule a second time
  after more inspection would be moving the goalposts.
- GC may be reported only as clearly labelled EXPLORATORY: every contrast with and without _b4g56, with the
  verified trigger-absent mechanism stated in full (38 non-zero gossip-input rows of 411,076; 2 gene firings,
  4 in fixg; no flipped decisions).
- **RG is the confirmatory arm** (strict gate, as registered).
