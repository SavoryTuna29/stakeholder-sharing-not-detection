"""Paper 7 batch 8 (exploratory manipulation check, prereg/b8_feedback_check.md). e3d_sim.py = e3c_sim.py + logged
readouts of the stakeholder feedback, consuming no random numbers. Reads runs/j2live/e3d_<arm>_b3s0/ (arms P, PC, PN,
PI; tags _b3s00.._b3s09) and the batch 3 runs runs/j2live/e3c_<arm>_b3s0/ with the same tags.
  - identity: every pre-existing log.csv column of the e3d run equals the e3c run, row for row (and test.csv bytes);
  - fb_gap per arm: hunt success when the poorer partner's pre-investment energy is >= INV_MAX minus when it is below,
    mean over generations 200-299 per tag, then mean over tags (with the per-tag range).
Writes runs/p7_feedback.json.  python analysis/p7_feedback.py"""
import csv
import json
import math
import os

import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = os.path.join(H, "runs", "j2live")


def main():
    out = {}
    for arm in ("P", "PC", "PN", "PI"):
        d = list(csv.reader(open(os.path.join(J, f"e3d_{arm}_b3s0", "log.csv"))))
        c = list(csv.reader(open(os.path.join(J, f"e3c_{arm}_b3s0", "log.csv"))))
        same = [r[:len(c[0])] for r in d] == c
        same_test = open(os.path.join(J, f"e3d_{arm}_b3s0", "test.csv"), "rb").read() == \
            open(os.path.join(J, f"e3c_{arm}_b3s0", "test.csv"), "rb").read()
        h = d[0]
        per = {}
        for r in d[1:]:
            if int(r[h.index("gen")]) >= 200:
                try:
                    v = float(r[h.index("fb_gap")])
                except ValueError:
                    v = math.nan
                per.setdefault(r[0], []).append(v)
        m = [float(np.nanmean(v)) for v in per.values() if not all(math.isnan(x) for x in v)]
        out[arm] = dict(identical_to_batch3=bool(same and same_test), fb_gap=float(np.mean(m)), fb_gap_median=float(np.median(m)), n=len(m),
                        range=[float(min(m)), float(max(m))])
    json.dump(out, open(os.path.join(H, "runs", "p7_feedback.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
