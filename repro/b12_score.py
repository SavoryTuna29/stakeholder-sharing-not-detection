"""Batch 12 scorer (designs/b12_gossip_gene.md; frozen with it). Reads <root>/e4i_<arm>_b12<w><block>/log.csv
(tag column). Readout per tag: gr_late = mean of gr_mean over generations 80-99 of 100 (the population mean of the
gossip-refusal gene, max(0, gr)). Paired bootstrap over tags, B 10000, seed 12345. HIT = registered direction with the
CI excluding 0. Every readout goes through readout_guard.require; no undefined state is registered (gr_mean is
defined every generation); anything missing stops the scorer.
  python b12_score.py [--root runs/j2live] [--out runs/b12_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

B = 10000
WORLDS = {"GC": dict(tags=[f"_b4g{i:02d}" for i in range(60)], blocks=6), "RG": dict(tags=[f"_b9g{i:02d}" for i in range(100)], blocks=10)}


class Cells:
    def __init__(self):
        self.c = {}

    def cell(self, a):
        return self.c[a]

    def vals(self, a, k):
        return {t: v[k] for t, v in self.c[a].items() if v is not None and k in v and not math.isnan(v[k])}


def load(root):
    c = Cells()
    for w, spec in WORLDS.items():
        for kind in ("g", "fixg", "inert"):
            arm = w + kind
            c.c[arm] = {t: None for t in spec["tags"]}
            for b in range(spec["blocks"]):
                d = os.path.join(root, f"e4i_{arm}_b12{w}{b}")
                try:
                    if "minutes" not in json.load(open(os.path.join(d, "config.json"))):
                        continue
                except Exception:
                    continue
                rows = {}
                for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
                    rows.setdefault(r["tag"], []).append(r)
                for t, rs in rows.items():
                    x = [float(r["gr_mean"]) for r in rs if 80 <= int(r["gen"]) <= 99]
                    c.c[arm][t] = dict(gr=float(np.mean(x)))
    return c


def paired(c, a1, a2, rng):
    v1, v2 = c.vals(a1, "gr"), c.vals(a2, "gr")
    ts = sorted(set(v1) & set(v2))
    x = np.array([v1[t] - v2[t] for t in ts])
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x),
                pos=int((x > 0).sum()))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b12_score.json"))
    a = ap.parse_args()
    c = load(a.root)
    if not all(all(v is not None for v in c.cell(x).values()) for x in c.c):
        print("pending"); return
    require(c, list(c.c), "gr")
    rng = np.random.default_rng(12345)
    C = {"P-1": paired(c, "GCg", "GCfixg", rng), "P-2": paired(c, "GCg", "GCinert", rng),
         "P-3": paired(c, "RGg", "RGinert", rng), "P-4": paired(c, "RGg", "RGfixg", rng)}
    up = lambda d: d["mean"] > 0 and d["ci"][0] > 0  # noqa: E731
    down = lambda d: d["mean"] < 0 and d["ci"][1] < 0  # noqa: E731
    verdicts = {"P-1": up(C["P-1"]), "P-2": down(C["P-2"]), "P-3": down(C["P-3"]), "P-4": up(C["P-4"])}
    cells = {arm: float(np.mean(list(c.vals(arm, "gr").values()))) for arm in c.c}
    json.dump(dict(verdicts={k: ("HIT" if v else "miss") for k, v in verdicts.items()}, contrasts=C, cells=cells),
              open(a.out, "w"), indent=1)
    print({k: ("HIT" if v else "miss") for k, v in verdicts.items()}, cells)


if __name__ == "__main__":
    main()
