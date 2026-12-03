"""Batch 3 addendum A scorer (designs/b3a_st7_addendum.md; frozen with it). ST-7 re-tested on 100 new seeds.
Reads <root>/e3c_<arm>_b3a<block>/log.csv (tag column) for arms PC and RC, tags _b3a00.._b3a99 (10 blocks of 10).
Readout ret per tag = mean of the defined window rows over the last third of the run (generations 200-299), exactly
as the frozen b3_score.py. Registered undefined state: every window row NaN (no shared hunt), excluded and listed;
anything else missing stops the scorer (readout_guard.require).
A-ST-7: d = ret(PC) - ret(RC), paired over tags; bootstrap B 10000, seed 12345.
  RESOLVED POSITIVE: mean > 0 and CI lower bound > 0;  RESOLVED NEGATIVE: CI upper bound < 0.02;  else UNRESOLVED.
  python b3a_score.py [--root runs/j2live] [--out runs/b3a_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

ARMS = ["PC", "RC"]
TAGS = [f"_b3a{i:02d}" for i in range(100)]
B = 10000


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


class Cells:
    def __init__(self):
        self.c = {}

    def cell(self, a):
        return self.c[a]

    def vals(self, a, k):
        return {t: v[k] for t, v in self.c[a].items() if v is not None and k in v and not math.isnan(v[k])}


def load(root):
    c = Cells()
    for arm in ARMS:
        c.c[arm] = {t: None for t in TAGS}
        for b in range(10):
            d = os.path.join(root, f"e3c_{arm}_b3a{b}")
            try:
                if "minutes" not in json.load(open(os.path.join(d, "config.json"))):
                    continue
            except Exception:
                continue
            L = {}
            for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
                L.setdefault(r["tag"], []).append(r)
            for tag, lr in L.items():
                g_end = max(int(r["gen"]) for r in lr)
                late = [r for r in lr if int(r["gen"]) >= 2 * (g_end + 1) // 3]
                x = [num(r["ret"]) for r in late]
                und = all(math.isnan(y) for y in x)
                c.c[arm][tag] = dict(ret=math.nan if und else float(np.nanmean(x)), no_share_window=und)
    return c


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b3a_score.json"))
    a = ap.parse_args()
    c = load(a.root)
    if not all(all(v is not None for v in c.cell(x).values()) for x in ARMS):
        print("pending"); return
    undefined = require(c, ARMS, "ret", undefined=lambda v: v.get("no_share_window", False))
    v1, v0 = c.vals("PC", "ret"), c.vals("RC", "ret")
    ts = sorted(set(v1) & set(v0))
    x = np.array([v1[t] - v0[t] for t in ts])
    rng = np.random.default_rng(12345)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    d = dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x),
             pos=int((x > 0).sum()))
    out = "RESOLVED POSITIVE" if d["mean"] > 0 and d["ci"][0] > 0 else ("RESOLVED NEGATIVE" if d["ci"][1] < 0.02 else "UNRESOLVED")
    res = dict(A_ST_7=out, new=d, undefined=undefined,
               cells={k: float(np.mean(list(c.vals(k, "ret").values()))) for k in ARMS})
    json.dump(res, open(a.out, "w"), indent=1)
    print(out, json.dumps(d), "undefined:", len(undefined))


if __name__ == "__main__":
    main()
