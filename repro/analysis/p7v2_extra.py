"""Paper 7 version 2: exploratory post-scoring numbers for section 6b, added after red-team review v2-1.
Reads shipped logs only (no simulator).
  b14.trig.<W>        own-arm trigger rate (mean trig_frac per unit, gens 0-99): median and IQR over units
  b14.gr.<W>.<arm>    population mean of max(0, gr): generation 0 and generations 80-99, mean over units
  b14.above_founder   GC own-arm units with gr_late > 0.02 (the founder level), out of units kept by the scorer
  b13.fail_trig       mean trig_frac of the two non-exempt identical r1 units
  b13.trig.<arm>      median and IQR over units of the gene's trigger rate in GCg (true gossip) and GCfixg (fixed wrong)
  b18.*               rise(Boff) one-sample; rise Bon - Boff; median per-population rise (Bon); share of the summed
                      rise from the top 5 populations; early Bon - Bfrz; ref_res and ref_para (Bon) early -> late;
                      parasite rows per population in the cue analysis (from runs/b18_cues.json.g*.raw.json)
Bootstrap B 10000, seed 12345.  python analysis/p7v2_extra.py"""
import csv
import glob
import json
import math
import os

import numpy as np

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = os.path.join(H, "runs", "j2live")


def ci(x, rng):
    x = np.asarray(x, float)
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def tagrows(d):
    L = {}
    for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
        L.setdefault(r["tag"], []).append(r)
    return L


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def nm(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return float(np.mean(xs)) if xs else math.nan


def main():
    rng = np.random.default_rng(12345)
    out = {}
    # batch 14
    for W, salts in (("GC", ("k1", "k2", "k3")), ("RG", ("k1",))):
        trig, gr = [], {a: {"g0": [], "late": []} for a in ("own", "inert")}
        above = kept = 0
        for arm in ("own", "inert"):
            for s in salts:
                for d in glob.glob(os.path.join(J, f"e4k_{W}{arm}_b14{s}_{W}?")):
                    for t, rs in tagrows(d).items():
                        g0 = num(rs[0]["gr_mean"]); gl = nm([num(r["gr_mean"]) for r in rs if 80 <= int(r["gen"]) <= 99])
                        gr[arm]["g0"].append(g0); gr[arm]["late"].append(gl)
                        if arm == "own":
                            tf = nm([num(r["trig_frac"]) for r in rs]); trig.append(tf)
                            if W == "GC" and tf >= 0.001:
                                kept += 1; above += gl > 0.02
        q = np.percentile(trig, [25, 50, 75])
        out[f"b14.trig.{W}"] = dict(median=float(q[1]), iqr=[float(q[0]), float(q[2])], n=len(trig))
        for arm in gr:
            out[f"b14.gr.{W}.{arm}"] = dict(g0=float(np.mean(gr[arm]["g0"])), late=float(np.mean(gr[arm]["late"])))
        if W == "GC":
            out["b14.above_founder"] = dict(above=int(above), of=int(kept))
    # batch 13: the two non-exempt identical r1 units
    v = []
    for t in ("_b4g15", "_b4g41"):
        f = glob.glob(os.path.join(J, "e4j_GCg_b13r1_GC?", t, "log.csv"))[0]
        v.append(nm([num(r["trig_frac"]) for r in csv.DictReader(open(f))]))
    out["b13.fail_trig"] = dict(_b4g15=v[0], _b4g41=v[1])
    # batch 13: how often each gene's trigger holds (mean trig_frac per unit over generations 0-99), per arm
    for arm in ("GCg", "GCfixg"):
        tr = []
        for d in glob.glob(os.path.join(J, f"e4j_{arm}_b13r?_GC?")):
            for t in glob.glob(os.path.join(d, "_b4g*")):
                tr.append(nm([num(r["trig_frac"]) for r in csv.DictReader(open(os.path.join(t, "log.csv")))]))
        q = np.percentile(tr, [25, 50, 75])
        out[f"b13.trig.{arm}"] = dict(median=float(q[1]), iqr=[float(q[0]), float(q[2])], n=len(tr))
    # batch 18
    U = {}
    for arm in ("Bon", "Bfix", "Boff", "Bfrz"):
        for s in ("u1", "u2"):
            for d in glob.glob(os.path.join(J, f"e4n_{arm}_b18{s}_?")):
                for t, rs in tagrows(d).items():
                    e = nm([num(r["para_gap"]) for r in rs if int(r["gen"]) <= 9])
                    l = nm([num(r["para_gap"]) for r in rs if 90 <= int(r["gen"]) <= 99])
                    U[(arm, t, s)] = dict(early=e, rise=l - e,
                                          rr0=nm([num(r["ref_res"]) for r in rs if int(r["gen"]) <= 9]),
                                          rr1=nm([num(r["ref_res"]) for r in rs if 90 <= int(r["gen"]) <= 99]),
                                          rp0=nm([num(r["ref_para"]) for r in rs if int(r["gen"]) <= 9]),
                                          rp1=nm([num(r["ref_para"]) for r in rs if 90 <= int(r["gen"]) <= 99]))
    tags = sorted({t for (_, t, _) in U})

    def pp(arm, k):
        return np.array([np.mean([U[(arm, t, s)][k] for s in ("u1", "u2")]) for t in tags])
    x = pp("Boff", "rise"); out["b18.rise_Boff"] = dict(mean=float(x.mean()), ci=ci(x, rng), pos=int((x > 0).sum()), n=len(x))
    x = pp("Bon", "rise") - pp("Boff", "rise"); out["b18.rise_Bon_minus_Boff"] = dict(mean=float(x.mean()), ci=ci(x, rng))
    r = pp("Bon", "rise"); srt = np.sort(r)[::-1]
    out["b18.rise_Bon_median"] = float(np.median(r))
    out["b18.rise_Bon_top5_share"] = float(srt[:5].sum() / r.sum())
    x = pp("Bon", "early") - pp("Bfrz", "early"); out["b18.early_Bon_minus_Bfrz"] = dict(mean=float(x.mean()), ci=ci(x, rng))
    out["b18.ref_res_Bon"] = dict(early=float(pp("Bon", "rr0").mean()), late=float(pp("Bon", "rr1").mean()))
    out["b18.ref_para_Bon"] = dict(early=float(pp("Bon", "rp0").mean()), late=float(pp("Bon", "rp1").mean()))
    for g in (0, 100):
        f = os.path.join(H, "runs", f"b18_cues.json.g{g}.raw.json")
        if os.path.isfile(f):
            pr = [v["para_rows"] for v in json.load(open(f)).values()]
            out[f"b18.cue_para_rows_g{g}"] = dict(median=float(np.median(pr)), min=int(min(pr)), max=int(max(pr)))
    json.dump(out, open(os.path.join(H, "runs", "p7v2_extra.json"), "w"), indent=1)
    print(json.dumps(out)[:1500])


if __name__ == "__main__":
    main()
