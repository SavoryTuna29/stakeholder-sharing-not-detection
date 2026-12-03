"""Batch 3 scorer (designs/b3_stakeholder.md; frozen with it). Reads runs/j2live/e3c_<arm>_b3s<block>/ (log.csv,
test.csv, test_summary.csv; tag column). Readouts per tag, generations 200-299 of 300 (last third):
  ret  = carrier's returned share of the kill (fair sharing), mean over the window;
  dgf  = detect_gap_fam (refusal of known offenders minus refusal of familiar non-offenders);
  disc = frozen zoo test: send to the honest cooperator minus mean send to {fake, always-defect}.
Every readout goes through readout_guard.require. Registered undefined state: ret and dgf are undefined in a run
whose window has no accepted hunt with a share (all window rows NaN); such runs are listed and excluded from that
readout only. Anything else missing stops the scorer. Paired bootstrap, B = 10000, seed 12345.
  python b3_score.py [--root runs/j2live] [--out runs/b3_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

B = 10000
TAGS = [f"_b3s{i:02d}" for i in range(30)]
ARMS = ["P", "PC", "PN", "PI", "RC", "PCshuf"]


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


def done(d):
    try:
        return "minutes" in json.load(open(os.path.join(d, "config.json")))
    except Exception:
        return False


def load(root):
    c = Cells()
    for arm in ARMS:
        c.c[arm] = {t: None for t in TAGS}
        for b in range(3):
            d = os.path.join(root, f"e3c_{arm}_b3s{b}")
            if not done(d):
                continue
            L, T = {}, {}
            for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
                L.setdefault(r["tag"], []).append(r)
            for r in csv.DictReader(open(os.path.join(d, "test.csv"))):
                T.setdefault(r["tag"], []).append(r)
            for tag, lr in L.items():
                g_end = max(int(r["gen"]) for r in lr)
                late = [r for r in lr if int(r["gen"]) >= 2 * (g_end + 1) // 3]
                col = lambda k: [num(r[k]) for r in late]  # noqa: E731
                nm = lambda k: float(np.nanmean(col(k))) if not all(math.isnan(x) for x in col(k)) else math.nan  # noqa: E731
                gen = max(int(r["gen"]) for r in T[tag])
                per = {r["type"]: num(r["send"]) for r in T[tag] if r["pop"] == "evolved" and r["cond"] == "normal"
                       and int(r["gen"]) == gen}
                v = dict(ret=nm("ret"), dgf=nm("detect_gap_fam"), steal=nm("steal_att"), refuse=nm("refuse"),
                         send=nm("send"), alive=nm("alive_end"),
                         disc=per["honest"] - (per["fake"] + per["alld"]) / 2,
                         no_share_window=all(math.isnan(x) for x in col("ret")))
                c.c[arm][tag] = v
    return c


def boot(x, rng):
    x = np.asarray(x, float)
    if len(x) < 2:
        return [math.nan, math.nan]
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def mci(d, a, k, rng):
    v = list(d.vals(a, k).values())
    return dict(mean=float(np.mean(v)) if v else math.nan, ci=boot(v, rng), n=len(v))


def paired(d, a1, a2, k, rng):
    v1, v2 = d.vals(a1, k), d.vals(a2, k)
    ts = sorted(set(v1) & set(v2))
    x = np.array([v1[t] - v2[t] for t in ts])
    return dict(mean=float(x.mean()) if len(x) else math.nan, ci=boot(x, rng), n=len(x), pos=int((x > 0).sum()))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b3_score.json"))
    a = ap.parse_args()
    d = load(a.root)
    if not all(all(v is not None for v in d.cell(x).values()) for x in ARMS):
        print("pending"); return
    und = lambda v: v.get("no_share_window", False)  # noqa: E731
    undefined = dict(ret=require(d, ARMS, "ret", undefined=und), dgf=require(d, ARMS, "dgf", undefined=und))
    require(d, ARMS, "disc")
    rng = np.random.default_rng(12345)
    c1 = paired(d, "P", "PC", "ret", rng)
    c2 = paired(d, "P", "PN", "ret", rng)
    c3 = paired(d, "P", "PI", "ret", rng)
    dgf = mci(d, "PC", "dgf", rng)
    c5 = paired(d, "PC", "P", "disc", rng)
    c6 = paired(d, "PC", "PCshuf", "ret", rng)
    c7 = paired(d, "PC", "RC", "ret", rng)
    hits = {"ST-1": c1["mean"] > 0 and c1["ci"][0] > 0,
            "ST-2": c2["ci"][1] < 0.05,
            "ST-3": c3["mean"] > 0 and c3["ci"][0] > 0,
            "ST-4": dgf["mean"] > 0.02 and dgf["ci"][0] > 0,
            "ST-5": c5["mean"] > 0 and c5["ci"][0] > 0,
            "ST-6": c6["mean"] > 0 and c6["ci"][0] > 0,
            "ST-7": c7["mean"] > 0 and c7["ci"][0] > 0}
    res = dict(hits=hits, undefined=undefined, P_minus_PC_ret=c1, P_minus_PN_ret=c2, P_minus_PI_ret=c3,
               PC_dgf=dgf, PC_minus_P_disc=c5, PC_minus_PCshuf_ret=c6, PC_minus_RC_ret=c7,
               cells={k: {x: mci(d, x, k, rng) for x in ARMS} for k in ("ret", "dgf", "disc", "steal", "refuse", "send", "alive")})
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    print({h: ("HIT" if x else "miss") for h, x in hits.items()}, "undefined:", undefined)


if __name__ == "__main__":
    main()
