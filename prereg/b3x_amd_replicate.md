# Batch 3 cross-class replicate on AMD (amd-1 = nucbox). EXPLORATORY (dated 2026-12-02, evening; lead request)
The frozen batch 3 jobs for arms P, PC, PI and RC (ST-1, ST-3, ST-7), the same tags _b3s00.._b3s29, re-run on nucbox
only. Its determinism against laptop for e3c_sim is untested, so it is pinned to one host. Outputs:
runs/j2live/e3c_<arm>_b3s<block>_amd/. Scored with the frozen b3_score.py logic on a copy root, with the outputs
renamed to the registered names. ST-7 is quoted in paper 7 only if it also holds here. Launch: after the k8
addendum pool frees nucbox.

## Change of host, 2026-12-02 6:30 pm (lead: the user OK'd PIT for research)
Run on PIT (amd-3: Ryzen 7 9800X3D; AMD class, CPU only, 1 thread) instead of nucbox, still pinned to one host, via
pit_run.sh (pit_reserve, 6 GB floor, cap 3 while FalloutNV runs). Outputs: runs/j2live/e3c_<arm>_b3s<block>_pit/.
Jobs, args and scoring are otherwise unchanged. The paper names the host as amd-3 / PIT.
