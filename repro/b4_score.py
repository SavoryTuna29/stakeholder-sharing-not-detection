"""Batch 4 scorer (designs/b4_gossip.md; frozen with it). Reads <root>/e4g_<arm>_b4g<block>/ (log.csv, test.csv;
tag column). Readouts per tag, generations 200-299 of 300 (last third), mean over the window rows that are defined:
  rep  = rep_gap: refusal of partners that are known offenders to some OTHER group-mate minus refusal of partners
         with no such record, both among partners that are NOT known offenders to the focal agent (true records);
  ret  = carrier's returned share of the kill;  dgf = detect_gap_fam (own-record detection, as in batches 2 and 3);
  disc = frozen zoo test (final generation, normal condition): send to honest minus mean send to {fake, alld}.
Every readout goes through readout_guard.require. Registered undefined state (all four readouts): every window row
is NaN for that readout (rep: no encounter of one of the two kinds in the window; ret/dgf: no accepted hunt with a
share, or no familiar/offender encounter; usually a collapsed village). Such runs are excluded from that readout only
and listed. Anything else missing stops the scorer. A contrast with fewer than 30 of 60 paired seeds defined is
UNRESOLVED (neither HIT nor miss). Paired bootstrap over tags, B = 10000, seed 12345.
  python b4_score.py [--root runs/j2live] [--out runs/b4_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

B = 10000
TAGS = [f"_b4g{i:02d}" for i in range(60)]
ARMS = ["G0", "GN", "GC", "GCshuf", "GCC", "GNC"]
NBLK = 6
MIN_N = 30
KEYS = {"rep": "rep_gap", "ret": "ret", "dgf": "detect_gap_fam"}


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
        for b in range(NBLK):
            d = os.path.join(root, f"e4g_{arm}_b4g{b}")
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
                v = {}
                for name, col in KEYS.items():
                    x = [num(r[col]) for r in late]
                    allnan = all(math.isnan(y) for y in x)
                    v[name] = math.nan if allnan else float(np.nanmean(x))
                    v["undef_" + name] = allnan
                gen = max(int(r["gen"]) for r in T[tag])
                per = {r["type"]: num(r["send"]) for r in T[tag] if r["pop"] == "evolved" and r["cond"] == "normal"
                       and int(r["gen"]) == gen}
                v["disc"] = per["honest"] - (per["fake"] + per["alld"]) / 2
                v["undef_disc"] = False
                for k in ("alive_end", "steal_att", "refuse", "send", "badrep_frac", "send_gap_rep"):
                    x = [num(r[k]) for r in late]
                    v[k] = float(np.nanmean(x)) if not all(math.isnan(y) for y in x) else math.nan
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


def verdict(c, ok):
    if c["n"] < MIN_N:
        return "UNRESOLVED"
    return "HIT" if ok else "miss"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b4_score.json"))
    a = ap.parse_args()
    d = load(a.root)
    if not all(all(v is not None for v in d.cell(x).values()) for x in ARMS):
        print("pending"); return
    undefined = {k: require(d, ARMS, k, undefined=lambda v, k=k: v.get("undef_" + k, False))
                 for k in ("rep", "ret", "dgf", "disc")}
    rng = np.random.default_rng(12345)
    pos = lambda c: c["mean"] > 0 and c["ci"][0] > 0  # noqa: E731
    C = {"G-1": paired(d, "GC", "GCshuf", "rep", rng),
         "G-2": paired(d, "GC", "GN", "rep", rng),
         "G-3": paired(d, "G0", "GN", "rep", rng),
         "G-4": paired(d, "GC", "G0", "rep", rng),
         "G-5": mci(d, "GC", "dgf", rng),
         "G-6": paired(d, "GC", "GCC", "ret", rng),
         "G-7": paired(d, "GCC", "GNC", "ret", rng),
         "G-8": paired(d, "GN", "GCC", "ret", rng),
         "G-9": paired(d, "GC", "GN", "disc", rng)}
    verdicts = {h: verdict(c, (c["mean"] > 0.02 and c["ci"][0] > 0) if h == "G-5" else pos(c)) for h, c in C.items()}
    res = dict(verdicts=verdicts, undefined=undefined, contrasts=C,
               cells={k: {x: mci(d, x, k, rng) for x in ARMS}
                      for k in ("rep", "ret", "dgf", "disc", "alive_end", "steal_att", "refuse", "send", "badrep_frac",
                                "send_gap_rep")})
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    print(verdicts, "undefined:", {k: len(v) for k, v in undefined.items()})


if __name__ == "__main__":
    main()
