"""b17_score_d1.py = frozen b17_score.py + deviation D1 (designs/b17_deviations.md): vals() skips runs whose readout
readout_guard.require removed (the registered undefined state). No definition changes.
Batch 17 scorer (designs/b17_stakeholder_unbundled.md; frozen with it). Reads <root>/e4m_<arm>_b17s<block>/log.csv
(tag column). Readout per tag, generations 200-299 of 300 (the last third, as paper 7's b3_score.py):
  ret = carrier's returned share of the kill, mean over the window. Also logged (not scored): steal_att, alive_end.
Registered undefined state (as b3): ret is undefined in a run whose window has no accepted hunt with a share (all
window rows NaN); such runs are listed and dropped from contrasts that use them. Anything else missing stops the
scorer (readout_guard). Paired bootstrap over tags, B 10000, seed 12345. HIT = registered direction with the 95% CI
excluding 0; P-6 is an upper-bound test.
  python b17_score.py [--root runs/j2live] [--out runs/b17_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

B = 10000
TAGS = [f"_b17s{i:02d}" for i in range(30)]
ARMS = ["P", "PI", "Pcost", "Pcap", "PN", "Pns", "PIns"]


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
        return {t: v[k] for t, v in self.c[a].items() if v is not None and k in v and not math.isnan(v[k])}  # D1


def load(root):
    c = Cells()
    for arm in ARMS:
        c.c[arm] = {t: None for t in TAGS}
        for b in range(3):
            d = os.path.join(root, f"e4m_{arm}_b17s{b}")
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
                col = lambda k: [num(r[k]) for r in late]  # noqa: E731
                nm = lambda k: float(np.nanmean(col(k))) if not all(math.isnan(x) for x in col(k)) else math.nan  # noqa: E731
                c.c[arm][tag] = dict(ret=nm("ret"), steal=nm("steal_att"), alive=nm("alive_end"),
                                     no_share_window=all(math.isnan(x) for x in col("ret")))
    return c


def diffs(c, a1, a2):
    v1, v2 = c.vals(a1, "ret"), c.vals(a2, "ret")
    ts = sorted(set(v1) & set(v2))
    return ts, np.array([v1[t] - v2[t] for t in ts])


def boot(x, rng):
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b17_score.json"))
    a = ap.parse_args()
    c = load(a.root)
    if not all(v is not None for arm in ARMS for v in c.cell(arm).values()):
        print("pending"); return
    und = {arm: sorted(t for t, v in c.cell(arm).items() if v["no_share_window"]) for arm in ARMS}
    require(c, ARMS, "ret", undefined=lambda v: v["no_share_window"])
    rng = np.random.default_rng(12345)
    C = {}
    for pid, (a1, a2) in {"P-1": ("P", "Pcost"), "P-2": ("P", "Pcap"), "P-4": ("Pns", "PIns"), "P-5": ("P", "PI"),
                          "P-6": ("P", "PN")}.items():
        ts, x = diffs(c, a1, a2)
        C[pid] = dict(mean=float(x.mean()), ci=boot(x, rng), n=len(x), pos=int((x > 0).sum()))
    # P-3 interaction: (P - PI) - (Pns - PIns), on tags defined in all four arms
    v = {arm: c.vals(arm, "ret") for arm in ("P", "PI", "Pns", "PIns")}
    ts = sorted(set.intersection(*[set(x) for x in v.values()]))
    x = np.array([(v["P"][t] - v["PI"][t]) - (v["Pns"][t] - v["PIns"][t]) for t in ts])
    C["P-3"] = dict(mean=float(x.mean()), ci=boot(x, rng), n=len(x), pos=int((x > 0).sum()))
    up = lambda d: d["mean"] > 0 and d["ci"][0] > 0  # noqa: E731
    V = {"P-1": up(C["P-1"]), "P-2": up(C["P-2"]), "P-3": up(C["P-3"]), "P-4": up(C["P-4"]), "P-5": up(C["P-5"]),
         "P-6": C["P-6"]["ci"][1] < 0.05}
    cells = {k: {arm: float(np.nanmean([w.get(k, math.nan) for w in c.cell(arm).values()])) for arm in ARMS} for k in ("ret", "steal", "alive")}  # D1
    out = dict(verdicts={k: ("HIT" if V[k] else "miss") for k in sorted(V)}, contrasts=C, cells=cells, undefined=und)
    json.dump(out, open(a.out, "w"), indent=1)
    print(out["verdicts"], {k: round(v, 3) for k, v in cells["ret"].items()})


if __name__ == "__main__":
    main()
