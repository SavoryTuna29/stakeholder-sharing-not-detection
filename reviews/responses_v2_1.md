# Responses to red-team review v2-1 (draft 7 → draft 8)

The review re-derived about 100 version 2 values with 0 mismatches. All items were wording, provenance or
disclosure, and all were accepted. New exploratory numbers are in section AG (repro/analysis/p7v2_extra.py).
- **M1:** batch 14 is described as a blunt any-record refusal gene.
  - The trigger rates (median 79% / 68%), the founder and inert-drift levels, the 31/172 units above founder level,
    and the absence of a matched-frequency control are all stated.
  - "Held far below drift" replaces "purged"; "cheater detection is selected against" is limited to this rule.
  - The fact that RG purges any refusal is stated.
- **M2:** the abstract and summary now separate the gossip gene by world. It is purged with random partners (b12
  P-3 and P-4 are named as the registered secondaries; P-4 is called uninformative because both arms sit at the
  floor). With persistent partners it is neutral to mildly costly, exploratory, gates failed.
- **M3:** "without gossip" becomes "no detectable contribution; CIs allow one as large as the evolved effect", with
  the exploratory gossip-off rise and on − off added. The cue analysis is described as descriptive: familiarity-
  related inputs, CIs touching 0, about 45 parasite rows per population, and the gossip input's informativeness not
  checked.
- **M4:** the distribution is reported: median rise +0.003, top 5 = 69%, resident refusal also rising. So is the 6×
  larger exploratory calibration estimate.
- **M5:** prereg/TIMELINE.md has a version 2 section (freeze commits, first and last runs, hosts), and the runner
  logs are shipped in prereg/runner_logs_v2/.
- **m1:** the frozen control is described as guarding against random-stream drift and regression artefacts; there is
  no between-generation village state.
- **m2:** the interaction's upper bound is reported (under a fifth of the effect), and the primaries are marked.
- **m3:** the cap part is called the cleaner result. The cost part raises theft and survival and was not crossed
  with NOSTEAL.
- **m4:** the §6b intro says the manipulation check was registered before freezing from batch 13 on. Batch 12's was
  added afterwards. Y.mancheck passed; the invalidity came from the lead's added condition.
- **m5:** abstract items are labelled exploratory / confirmatory.
- **m6:** pointers added in §5 (positive control), §5 ("Why might free information go unused?") and §7 (first
  bullet).
- **m7:** batch 18 is stated to have run without its registered precondition, by the lead's decision.
- **Nits:**
  - n1: kept.
  - n2: labels added (Y.clipcheck.GCg, AG.b13.fail_trig, AE.A.*, AG.b14.*).
  - n3: results-note rounding left as is; the paper cites numbers.txt.
  - n4: the batch 17r note's host justification is corrected.
  - n5: a README note on hashes and line endings, and `.gitattributes`.
