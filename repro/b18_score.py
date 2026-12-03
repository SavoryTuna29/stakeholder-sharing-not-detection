"""Batch 18 scorer (designs/b18_detection_evolves.md; frozen with it). e4n_sim runs on msi:
<root>/e4n_<arm>_b18<salt>_<block>/log.csv (tag column); arms Bon (gossip on), Bfix (partner-fixed shuffled gossip),
Boff (gossip off), Bfrz (gossip on, genomes frozen); salts u1, u2; source populations _b4g10.._b4g59.
Per unit (source population, salt) and arm, from the log (resident-only readouts):
  early = mean para_gap over generations 0-9; late = mean para_gap over 90-99; rise = late - early;
  nk_late = mean para_gap_nk over generations 90-99. (nanmean over rows; a readout whose rows are all NaN is the
  registered undefined state: no resident-parasite encounter of that kind; the unit is dropped from contrasts that
  need it, and listed.)
Per source population, an arm's value is the mean over its defined units. Paired bootstrap over source populations
(B 10000, seed 12345). HIT = registered direction with the 95% CI excluding 0 (P-4: one-sample, CI lower > 0).
  python b18_score.py [--root runs/j2live] [--out runs/b18_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

B = 10000
TAGS = [f"_b4g{i:02d}" for i in range(10, 60)]
SALTS = ("u1", "u2")
ARMS = ("Bon", "Bfix", "Boff", "Bfrz")
KEYS = ("rise", "nk_late", "early", "late")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def nm(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return float(np.mean(xs)) if xs else math.nan


class Cells:
    def __init__(self):
        self.c = {}

    def cell(self, a):
        return self.c[a]


def load(root):
    U = {}
    for arm in ARMS:
        for s in SALTS:
            for b in range(5):
                d = os.path.join(root, f"e4n_{arm}_b18{s}_{b}")
                try:
                    if "minutes" not in json.load(open(os.path.join(d, "config.json"))):
                        continue
                except Exception:
                    continue
                L = {}
                for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
                    L.setdefault(r["tag"], []).append(r)
                for t, rs in L.items():
                    e = nm([num(r["para_gap"]) for r in rs if int(r["gen"]) <= 9])
                    l = nm([num(r["para_gap"]) for r in rs if 90 <= int(r["gen"]) <= 99])
                    U[(arm, t, s)] = dict(early=e, late=l, rise=l - e, nk_late=nm([num(r["para_gap_nk"]) for r in rs if 90 <= int(r["gen"]) <= 99]))
    return U


def per_pop(U, arm, k):
    out = {}
    for t in TAGS:
        v = [U[(arm, t, s)][k] for s in SALTS if not math.isnan(U[(arm, t, s)][k])]
        if v:
            out[t] = float(np.mean(v))
    return out


def boot(x, rng):
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b18_score.json"))
    a = ap.parse_args()
    U = load(a.root)
    if not all((arm, t, s) in U for arm in ARMS for t in TAGS for s in SALTS):
        print("pending"); return
    c = Cells()
    c.c = {arm: {f"{t}{s}": dict(U[(arm, t, s)]) for t in TAGS for s in SALTS} for arm in ARMS}  # copies: require() pops undefined keys
    und = {k: sorted(f"{arm}{t}{s}" for arm in ARMS for t in TAGS for s in SALTS if math.isnan(U[(arm, t, s)][k])) for k in KEYS}
    for k in ("rise", "nk_late"):
        require(c, list(ARMS), k, undefined=lambda v, k=k: True)
    rng = np.random.default_rng(12345)
    C = {}
    for pid, (a1, a2, k) in {"P-1": ("Bon", "Bfrz", "rise"), "P-2": ("Bon", "Bfix", "nk_late"),
                             "P-3": ("Bon", "Boff", "nk_late")}.items():
        v1, v2 = per_pop(U, a1, k), per_pop(U, a2, k)
        ts = sorted(set(v1) & set(v2))
        x = np.array([v1[t] - v2[t] for t in ts])
        C[pid] = dict(mean=float(x.mean()), ci=boot(x, rng), n=len(x), pos=int((x > 0).sum()))
    x = np.array(list(per_pop(U, "Bon", "rise").values()))
    C["P-4"] = dict(mean=float(x.mean()), ci=boot(x, rng), n=len(x), pos=int((x > 0).sum()))
    V = {p: C[p]["mean"] > 0 and C[p]["ci"][0] > 0 for p in C}
    cells = {k: {arm: float(np.mean(list(per_pop(U, arm, k).values()))) for arm in ARMS} for k in KEYS}
    out = dict(verdicts={k: ("HIT" if V[k] else "miss") for k in sorted(V)}, contrasts=C, cells=cells, undefined=und)
    json.dump(out, open(a.out, "w"), indent=1)
    print(out["verdicts"], cells["rise"], {k: len(v) for k, v in und.items()})


if __name__ == "__main__":
    main()
