# Batch 4 cross-class replicate on intel-1 (msi). EXPLORATORY (written 21:31 PIT clock, 2026-12-02)
Paper 7 review 1 (m6) noted that e4g_sim (Study 3) ran only on amd-3 and was never cross-checked. All 36 frozen
batch 4 jobs (runs/b4_queue.json, same args and tags _b4g00.._b4g59) re-run on msi; outputs
runs/j2live/e4g_<arm>_b4g<block>_msi/. Compared byte for byte with the amd-3 outputs and scored with the frozen
b4_score.py on a renamed copy root. Reported in paper 7 as an exploratory hardware check, not a new sample.

Addition (21:34 PIT clock): the 18 batch 7 jobs (e4h_sim.py) re-run on msi the same way, after batch 4;
outputs runs/j2live/e4h_<arm>_b7g<block>_msi/.
