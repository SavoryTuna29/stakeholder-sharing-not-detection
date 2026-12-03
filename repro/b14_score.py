"""Batch 14 scorer (designs/b14_detection_gene.md; frozen with it). Simulator e4k_sim.py (GR_TRIG 1: own-record trigger)
on PIT. Worlds GC (60 source populations x salts k1,k2,k3) and RG (100 source populations x salt k1).
Reads <root>/e4k_<W><arm>_b14<salt>_<W><block>/log.csv (tag column), arms own (gene active) and inert.
  gr_late = mean of gr_mean over generations 80-99 of 100, per unit (source population, salt) and arm.
  trig    = mean of trig_frac over generations 0-99 in the unit's own-arm run.
Registered exclusion: a unit with trig < 0.001 is dropped from both arms and listed. Per source population, the arm
value is the mean over its remaining units; populations with no units left are dropped. Paired bootstrap over source
populations, B 10000, seed 12345 (fresh rng per world). HIT = registered direction with the 95% CI excluding 0.
Secondary: no exclusion. readout_guard.require on every readout; anything missing stops the scorer.
  python b14_score.py [--root runs/j2live] [--out runs/b14_score.json]"""
import argparse
import csv
import json
import os

import numpy as np

from readout_guard import require

B = 10000
WORLDS = {"GC": dict(tags=[f"_b4g{i:02d}" for i in range(60)], blocks=6, salts=("k1", "k2", "k3")),
          "RG": dict(tags=[f"_b9g{i:02d}" for i in range(100)], blocks=10, salts=("k1",))}
ARMS = ("own", "inert")
TRIG_MIN = 0.001
PRED = {"P-1": ("GC", "down"), "P-2": ("RG", "down")}


class Cells:
    def __init__(self):
        self.c = {}

    def cell(self, a):
        return self.c[a]


def load(root, w):
    spec = WORLDS[w]
    gr, trig = {}, {}
    for arm in ARMS:
        for s in spec["salts"]:
            for b in range(spec["blocks"]):
                d = os.path.join(root, f"e4k_{w}{arm}_b14{s}_{w}{b}")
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
                    if arm == "own":
                        trig[(t, s)] = float(np.mean([float(r["trig_frac"]) for r in rs]))
    return gr, trig


def per_pop(gr, units, tags):
    out = {}
    for arm in ARMS:
        out[arm] = {}
        for t in tags:
            us = [s for (tt, s) in units if tt == t]
            if us:
                out[arm][t] = float(np.mean([gr[(arm, t, s)] for s in us]))
    return out


def paired(v1, v2, rng):
    ts = sorted(set(v1) & set(v2))
    x = np.array([v1[t] - v2[t] for t in ts])
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x),
                pos=int((x > 0).sum()))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b14_score.json"))
    a = ap.parse_args()
    out = dict(verdicts={}, contrasts={}, cells={}, excluded_units={}, secondary_no_exclusion={})
    for pid, (w, direction) in PRED.items():
        spec = WORLDS[w]
        gr, trig = load(a.root, w)
        units = [(t, s) for t in spec["tags"] for s in spec["salts"]]
        if not all((arm, t, s) in gr for arm in ARMS for (t, s) in units) or len(trig) != len(units):
            print("pending"); return
        c = Cells()
        c.c = {w + arm: {f"{t}{s}": dict(gr=gr[(arm, t, s)]) for (t, s) in units} for arm in ARMS}
        c.c[w + "trig"] = {f"{t}{s}": dict(gr=trig[(t, s)]) for (t, s) in units}
        require(c, list(c.c), "gr")
        kept = [u for u in units if trig[u] >= TRIG_MIN]
        P, Pall = per_pop(gr, kept, spec["tags"]), per_pop(gr, units, spec["tags"])
        C = paired(P["own"], P["inert"], np.random.default_rng(12345))
        Call = paired(Pall["own"], Pall["inert"], np.random.default_rng(12345))
        hit = (C["mean"] < 0 and C["ci"][1] < 0) if direction == "down" else (C["mean"] > 0 and C["ci"][0] > 0)
        out["verdicts"][pid] = "HIT" if hit else "miss"
        out["contrasts"][pid] = C
        out["secondary_no_exclusion"][pid] = Call
        out["cells"].update({w + arm: float(np.mean(list(P[arm].values()))) for arm in ARMS})
        out["excluded_units"][w] = sorted(f"{t}{s}" for (t, s) in units if trig[(t, s)] < TRIG_MIN)
    json.dump(out, open(a.out, "w"), indent=1)
    print(out["verdicts"], out["cells"], {k: len(v) for k, v in out["excluded_units"].items()})


if __name__ == "__main__":
    main()
