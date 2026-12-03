# Batch 17: unbundling paper 7's stakeholder link. PRE-REGISTRATION
(written from 03:11:56 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b17_stakeholder_unbundled.sha256)

Lead's queue item 4. Paper 7 Study 2:
- cutting death and making hunting investment free (PC) lowers the carrier's returned share from 0.21 to 0.11;
- making investment free alone (PI) lowers it as much (0.116);
- but INV_FREE bundles two things (investment is not deducted from energy, and is not capped by it), and it also
  raised theft five-fold and nearly removed death.
Batch 17 splits INV_FREE into its parts and crosses it with a theft switch.

**Disclosure.**
- Written after paper 7 (P − PI 0.116, P − PN null).
- A 40-generation, 2-tag pilot showed returned share: P 0.27, cost removed 0.10, cap removed 0.19, theft off 0.26.
- A 6-generation smoke of all 21 jobs was used for the manipulation check and a scorer dry run.

## G25
Not a new idea: a mechanism decomposition of paper 7 (stakeholder effect: Roberts 2005; partner-capacity feedback).

## Simulator: e4m_sim.py = e4l_sim.py (as in batch 15) + three switches (all off = e4l exactly)
- **INV_NOCOST:** investment not deducted (still capped by current energy).
- **INV_NOCAP:** investment not capped by current energy (still deducted; energy may go negative, so death).
- **NOSTEAL:** theft disabled (draws kept, so the random stream is unchanged).
Verified before freezing (2 tags, 40 generations):
- e4m P == e4l P;
- INV_NOCOST + INV_NOCAP == INV_FREE;
- e4m P == e3c P (paper 7's Study 2 simulator) on every shared log column;
- each switch changes the log.

## Arms (all PERSIST 1, as Study 2's P; from random genomes, 300 generations; fresh seeds _b17s00.._b17s29)
| Arm | Switches |
|---|---|
| P | none |
| PI | INV_FREE (replicates Study 2's PI) |
| Pcost | INV_NOCOST |
| Pcap | INV_NOCAP |
| PN | NODEATH (replicates ST-2) |
| Pns | NOSTEAL |
| PIns | INV_FREE + NOSTEAL |
- 210 runs in 21 jobs. **Host:** msi only (intel-1, Study 2's class), pinned (runs/b17_queue_msi.json).

## Readout (b17_score.py; as paper 7's b3_score.py)
- ret = returned share, mean over generations 200–299.
- Registered undefined state: a window with no share (dropped from contrasts that need it, and listed).
- Paired bootstrap over tags, B 10000, seed 12345.

## Predictions
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | ret P − Pcost > 0 | removing the energy COST of investment alone lowers sharing | 0.7 |
| **P-2 (primary)** | ret P − Pcap > 0 | removing the energy CAP alone lowers sharing | 0.45 |
| **P-3 (primary)** | (P − PI) − (Pns − PIns) > 0 | part of INV_FREE's effect runs through theft | 0.35 |
| P-4 | ret Pns − PIns > 0 | INV_FREE still lowers sharing with theft off | 0.6 |
| P-5 | ret P − PI > 0 | replication of Study 2 ST-3 | 0.8 |
| P-6 | ret P − PN, CI upper < 0.05 | replication of ST-2: removing death alone does not remove sharing | 0.55 |
- HIT = registered direction with the 95% CI excluding 0 (P-6: upper bound < 0.05).
- Exploratory: steal_att and alive_end per arm.

## Manipulation check (designs/mancheck_b17.json)
- **Smoke, before freezing** (6 generations, all 210 runs): PASSED. PERSIST, INV_FREE, INV_NOCOST, INV_NOCAP,
  NODEATH and NOSTEAL are each recorded with the right value per arm; P vs every arm, Pns vs PIns, Pcost vs PI and
  Pcap vs PI: 0 identical pairs.
- **Gate, before scoring:** the same on the 300-generation runs, strict. On FAIL, the failing contrast is invalid.
