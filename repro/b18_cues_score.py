"""Batch 18 secondary cue analysis, aggregation (designs/b18_detection_evolves.md; frozen with it).
Runs b18_cues.py on the Bon arm, salt u1 (50 source populations), at generation 0 and generation 100, then reports per
feature: mean importance over populations with a bootstrap 95% CI (B 10000, seed 12345), at each generation and the
paired change (100 - 0). Descriptive (no HIT/miss).
  python b18_cues_score.py [--root runs/j2live] [--out runs/b18_cues.json]"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FEAT = ["gp", "gn", "ni", "sig", "rep", "energy"]


def boot(x, rng):
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(HERE, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(HERE, "runs", "b18_cues.json"))
    a = ap.parse_args()
    R = {}
    for gen in (0, 100):
        f = a.out + f".g{gen}.raw.json"
        subprocess.run([sys.executable, os.path.join(HERE, "b18_cues.py"), "--runs", os.path.join(a.root, "e4n_Bon_b18u1_?"),
                        "--gen", str(gen), "--out", f], check=True)
        R[gen] = {os.path.basename(k): v for k, v in json.load(open(f)).items()}
    rng = np.random.default_rng(12345)
    tags = sorted(set(R[0]) & set(R[100]))
    out = dict(n=len(tags), gap={g: dict(mean=float(np.mean([R[g][t]["gap"] for t in tags])),
                                         ci=boot(np.array([R[g][t]["gap"] for t in tags]), rng)) for g in (0, 100)}, imp={})
    for k in FEAT:
        x0 = np.array([R[0][t]["imp"][k] for t in tags]); x1 = np.array([R[100][t]["imp"][k] for t in tags])
        out["imp"][k] = dict(g0=dict(mean=float(x0.mean()), ci=boot(x0, rng)), g100=dict(mean=float(x1.mean()), ci=boot(x1, rng)),
                             change=dict(mean=float((x1 - x0).mean()), ci=boot(x1 - x0, rng)))
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps({k: round(v["g100"]["mean"], 4) for k, v in out["imp"].items()}))


if __name__ == "__main__":
    main()
