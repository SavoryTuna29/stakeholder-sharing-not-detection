# Prereg checklist (every new batch; lead 12-02 after the batch 10 config bug)

Before freezing:
1. **G25 check** and readout_guard v2 as before.
2. **Strict config.** Every new j2-family launcher calls `cfg_guard.install(expR, Config2, globals())` with the
   Config2 of the simulator it actually runs. An unknown experimental config key then raises
   `UnknownConfigField` instead of being silently dropped. e-sims set module constants directly, and their
   config.json records `consts`.
3. **Manipulation-check spec.** Write `designs/mancheck_<batch>.json` (see `mancheck.py`). List:
   - every manipulated field with its expected value per arm (it must appear in every run's config.json);
   - every pair of arms that must differ (paired runs must not be byte-identical; default tolerance 0).
4. **Smoke test.** Run 2–3 generations of each manipulated arm and its control. `python mancheck.py <spec>
   --root <smoke dir>` must PASS before freezing. Name the spec in the prereg and hash it with the prereg.
5. **Minimum trigger rate (gene-insertion designs; lead 12-03 after batch 12 GC).** When a design inserts a gene or
   rule that acts only under a trigger, register in advance:
   - a per-population minimum trigger rate (e.g. the fraction of policy rows where the trigger holds), and how it is
     measured;
   - that populations below it are excluded from the confirmatory contrasts and reported separately.
   Measure it with an instrumented re-run, as in `b12_clipcheck.py`.
6. **Determinism class pinned**; the frozen time comes only from `$(date +%H:%M:%S)` in the command.

Before scoring:
7. Run `mancheck.py` on the full run set as a gate. On FAIL, the failing contrast is invalid and is reported, not
   scored. Any tolerance above 0 must be registered in `<batch>_deviations.md` with its reason before scoring, and
   identical pairs are listed.
8. Two red-team passes before publishing (the second on the final draft).
