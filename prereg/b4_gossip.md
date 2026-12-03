# Batch 4: cheap, clean gossip in the stakeholder village. PRE-REGISTRATION (dated 2026-12-02, 7:20 pm)

Lead request 12-02 (option a): in the E3b/E3c village, make information about partners' past behaviour cheap and
public. Does reputation-based discrimination of cheaters evolve once information is cheap, and does the stakeholder
link still dominate sharing?

## Background (from batches 2 and 3; papers 6 and 7)
- In E3b/E3c the policy already receives a public reputation input, `rep`: the mean record (good minus bad acts) of
  GOSSIP_K = 3 random group-mates about the partner, plus Gaussian noise (SD 0.3). Detection still did not evolve
  (batch 2: no detection in persistent partnerships; batch 3 ST-4/ST-5 miss).
- Batch 3: sharing is held up by the stakeholder link (a partner's capacity to hunt next time); cutting it removes
  sharing (ST-1, ST-3 hit) and does not make detection evolve.
- Open question: was gossip simply too thin and noisy to be worth using?

## G25 related-work check (6:55-7:10 pm)
alphaXiv searches (runs/b4_g25_search.txt): recent work is mostly LLM-agent or RL reputation systems (e.g. 2602.07777
gossip-driven indirect reciprocity in LLM agents; 2606.04359 emergent reputation with MARL; 2611.41293 reactivity in a
repeated trust game). The classic theory (image scoring, indirect reciprocity under private assessment, gossip in
public-goods experiments, biological markets and partner choice) predicts that cheap, reliable reputation supports
discrimination. What is new here: discrimination has to evolve inside a small neural policy that also controls
hunting, sharing, theft and signalling, with reputation as one input among six, and we test it against the
stakeholder mechanism in the same world. References are verified (with DOIs) at paper time, not here.

## Simulator
`e4g_sim.py` = `e3c_sim.py` (frozen in batch 3) + one switch and new readouts (module docstring). With GOSSIP_MODE=0,
every pre-existing log column is byte-identical to e3c_sim.py (test_e4g.py, 7/7 pass), so G0 is exactly batch 3's
arm P on new seeds.
- GOSSIP_MODE 0 on, 1 off (rep = 0; draw still made), 2 shuffled (gossip about a random other group-mate, from a
  side stream; the main random stream is unchanged in all modes).
- Gossip quality via the existing constants: "clean, complete" = GOSSIP_K=8 (every other group-mate), GOSSIP_SD=0.
- New readouts, noise-free and never shuffled: badrep = the partner is a known offender (gn >= 0.5) to some OTHER
  group-mate; rep_gap = refusal of badrep partners minus refusal of clean partners, both among partners that are not
  known offenders to the focal agent (so own records cannot explain it).
- In the frozen zoo test, gossip is noise only (newcomers); with GOSSIP_SD=0 it is exactly 0.

## Arms (village A, PERSIST=1, 300 generations, N = 50, groups of 10)
| Arm | Gossip | Stakeholder link |
|---|---|---|
| G0 | as batch 3 (K 3, SD 0.3) | intact |
| GN | off | intact |
| GC | clean, complete (K 8, SD 0) | intact |
| GCshuf | clean, complete, about the wrong agent | intact |
| GCC | clean, complete | cut (NODEATH=1, INV_FREE=1, as batch 3 PC) |
| GNC | off | cut |

Seeds: tags _b4g00.._b4g59 (60 per arm, fresh; same tag = same seed across arms, paired). 36 jobs (6 arms x 6
blocks of 10 tags), runs/b4_queue.json.

## Readouts and predictions (frozen)
Per tag, mean over generations 200-299 of the defined window rows. rep = rep_gap, ret = returned share of the kill,
dgf = detect_gap_fam, disc = frozen zoo test (honest minus mean of fake and always-defect). Paired bootstrap over tags,
B 10000, seed 12345. HIT = mean > 0 and CI lower bound > 0 (G-5: mean > 0.02 and CI lower > 0).

| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **G-1 (primary)** | rep: GC − GCshuf > 0 | clean gossip is used to refuse bad-reputation partners | 0.55 |
| G-2 | rep: GC − GN > 0 | same, against gossip off | 0.55 |
| G-3 | rep: G0 − GN > 0 | batch 3's thin, noisy gossip is already used | 0.35 |
| G-4 | rep: GC − G0 > 0 | cleaner gossip, more discrimination (dose) | 0.4 |
| G-5 | dgf(GC) > 0.02 | own-record cheater detection finally evolves | 0.15 |
| **G-6 (primary)** | ret: GC − GCC > 0 | with clean gossip, the stakeholder link still holds up sharing | 0.8 |
| G-7 | ret: GCC − GNC > 0 | clean gossip rescues some sharing when the link is cut | 0.3 |
| G-8 | ret: GN − GCC > 0 | removing the link costs more sharing than removing gossip | 0.7 |
| G-9 | disc: GC − GN > 0 | gossip-rich worlds transfer more discrimination to the zoo test | 0.2 |

Why rep_gap is only scored as contrasts: in the pilot, rep_gap is already slightly positive in G0 (bad-reputation
partners also differ in features the policy sees directly), so only the comparison with the off and shuffled
controls isolates the use of gossip.

## Undefined and missing readouts (readout_guard v2)
Registered undefined state, for each readout: every window row is NaN (rep: no encounter of one of the two kinds;
ret: no accepted hunt with a share; dgf: no familiar or offender encounter; usually a collapsed village). Those runs
are excluded from that readout only and listed. Anything else missing stops the scorer. A contrast with fewer than 30
of 60 paired seeds defined is UNRESOLVED. In the pilot, about 3 in 10 GC villages collapsed (ret undefined); a dry run
on relabelled pilot data gave paired n = 42 for G-6.

## Pilot (throwaway seeds _b4cal00..09; excluded from every result)
Arms G0, GC, GCC on PIT, 7:11-7:13 pm: the readouts are defined and each 10-tag job takes about 1 minute. The pilot
was used for runtime, readout definedness and the undefined-state rule only; no threshold was set from it.

## Host and determinism
All 36 jobs on PIT only (amd-3, Ryzen 7 9800X3D, CPU, 1 thread) via pit_run.sh (pit_reserve, 6 GB floor, 3-job cap
while games run). e3c_sim (the parent) was byte-identical between msi and PIT in batch 3. A cross-class replicate is
not planned; if a primary sits near its threshold, an exploratory msi rerun follows (as for papers 5-7).

## Scoring
`python b4_score.py` (frozen with this file). Results go in designs/b4_RESULTS.md; deviations in a separate dated file.
