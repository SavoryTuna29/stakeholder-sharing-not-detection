"""Batch 13 scorer (designs/b13_gc_replication.md; frozen with it). GC world only, simulator e4j_sim.py on msi.
Unit = (source population tag, salt r1|r2|r3). Reads <root>/e4j_<arm>_b13<salt>_GC<block>/log.csv (tag column).
  gr_late  = mean of gr_mean over generations 80-99 of 100 (per unit and arm), as in batch 12.
  trig     = mean of trig_frac over generations 0-99 in the unit's GCg run (the gene's trigger rate).
Registered exclusion: a unit with trig < 0.001 is dropped from every arm. Per source population, the arm value is the
mean over its remaining units. Source populations with no units left are dropped. Paired bootstrap over source
populations (cluster = source population), B 10000, seed 12345. HIT = registered direction with the 95% CI
excluding 0. E-1 (equivalence) = 90% CI of GCg - GCinert inside [-0.05, +0.05]. Secondary: the same contrasts with
no exclusion. Every readout goes through readout_guard.require; anything missing stops the scorer.
  python b13_score.py [--root runs/j2live] [--out runs/b13_score.json]"""
import argparse
import csv
import json
import os

import numpy as np

from readout_guard import require

B = 10000
TAGS = [f"_b4g{i:02d}" for i in range(60)]
SALTS = ("r1", "r2", "r3")
ARMS = ("GCg", "GCfixg", "GCinert")
TRIG_MIN = 0.001


class Cells:
    def __init__(self):
        self.c = {}

    def cell(self, a):
        return self.c[a]


def load(root):
    gr, trig = {}, {}
    for arm in ARMS:
        for s in SALTS:
            for b in range(6):
                d = os.path.join(root, f"e4j_{arm}_b13{s}_GC{b}")
                try:
                    if "minutes" not in json.load(open(os.path.join(d, "config.json"))):
                        continue
                except Exception:
                    continue
                rows = {}
                for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
                    rows.setdefault(r["tag"], []).append(r)
                for t, rs in rows.items():
                    gr[(arm, t, s)] = float(np.mean([float(r["gr_mean"]) for r in rs if 80 <= int(r["gen"]) <= 99]))
                    if arm == "GCg":
                        trig[(t, s)] = float(np.mean([float(r["trig_frac"]) for r in rs]))
    return gr, trig


def per_pop(gr, units):
    out = {}
    for arm in ARMS:
        out[arm] = {}
        for t in TAGS:
            us = [s for (tt, s) in units if tt == t]
            if us:
                out[arm][t] = float(np.mean([gr[(arm, t, s)] for s in us]))
    return out


def paired(v1, v2, rng, level=95):
    ts = sorted(set(v1) & set(v2))
    x = np.array([v1[t] - v2[t] for t in ts])
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    lo = (100 - level) / 2
    return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, lo)), float(np.percentile(bs, 100 - lo))], n=len(x),
                pos=int((x > 0).sum()))


def score(P, rng):
    C = {"P-1": paired(P["GCg"], P["GCfixg"], rng), "P-2": paired(P["GCg"], P["GCinert"], rng),
         "P-3": paired(P["GCfixg"], P["GCinert"], rng)}
    rng2 = np.random.default_rng(12345)
    C["E-1"] = paired(P["GCg"], P["GCinert"], rng2, level=90)
    up = lambda d: d["mean"] > 0 and d["ci"][0] > 0  # noqa: E731
    down = lambda d: d["mean"] < 0 and d["ci"][1] < 0  # noqa: E731
    V = {"P-1": up(C["P-1"]), "P-2": down(C["P-2"]), "P-3": down(C["P-3"]),
         "E-1": C["E-1"]["ci"][0] > -0.05 and C["E-1"]["ci"][1] < 0.05}
    return C, {k: ("HIT" if v else "miss") for k, v in V.items()}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b13_score.json"))
    a = ap.parse_args()
    gr, trig = load(a.root)
    all_units = [(t, s) for t in TAGS for s in SALTS]
    if not all((arm, t, s) in gr for arm in ARMS for (t, s) in all_units) or len(trig) != len(all_units):
        print("pending"); return
    c = Cells()
    c.c = {arm: {f"{t}{s}": dict(gr=gr[(arm, t, s)]) for (t, s) in all_units} for arm in ARMS}
    c.c["trig"] = {f"{t}{s}": dict(gr=trig[(t, s)]) for (t, s) in all_units}
    require(c, list(c.c), "gr")
    kept = [u for u in all_units if trig[u] >= TRIG_MIN]
    excluded = sorted(f"{t}{s}" for (t, s) in all_units if trig[(t, s)] < TRIG_MIN)
    P, Pall = per_pop(gr, kept), per_pop(gr, all_units)
    C, V = score(P, np.random.default_rng(12345))
    Call, Vall = score(Pall, np.random.default_rng(12345))
    cells = {arm: float(np.mean(list(P[arm].values()))) for arm in ARMS}
    out = dict(verdicts=V, contrasts=C, cells=cells, excluded_units=excluded, n_units_kept=len(kept),
               n_pops_kept=len(P["GCg"]), secondary_no_exclusion=dict(verdicts=Vall, contrasts=Call))
    json.dump(out, open(a.out, "w"), indent=1)
    print(V, cells, "excluded:", excluded, "| no-exclusion:", Vall)


if __name__ == "__main__":
    main()
