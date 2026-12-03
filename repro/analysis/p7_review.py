"""Paper 7 numbers added after red-team review 1 (draft 2 -> 3). ALL EXPLORATORY / POST HOC; not part of any frozen
scorer. Reads the shipped CSVs (runs/j2live/e3c_*, e4g_*), runs/pilot/ and runs/e4g_final_genomes.npz.
  - per-tag late means (generations 200-299) and paired post hoc contrasts for Study 3 (sharing GC-GN, GC-GCshuf;
    refusal and theft G0-GN, GC-GN; rep_gap GCC-GC);
  - sensitivity: undefined sharing scored as 0 (G-6, G-8, ST-2 P-PN);
  - ST-7 bootstrap-seed sensitivity (share of 200 alternative bootstrap seeds with CI lower bound > 0) and a t-interval;
  - genome probe on the final Study 3 genomes: refusal probability at rep = -0.5 minus at rep = +0.5, other inputs
    fixed at a typical familiar partner (log1p good 0.5, log1p bad 0, log1p encounters 1, signal +1, own energy 0);
  - Study 1 calibration means (settings calA_p0 / calA_p1) and the batch 3 returned share at generations 0-9.
Writes runs/p7_review.json.  python analysis/p7_review.py"""
import csv
import json
import math
import os

import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = 10000
B4 = ["G0", "GN", "GC", "GCshuf", "GCC", "GNC"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def late(path, keys, blocks, lo=200, hi=299):
    """{tag: {key: late mean (nan if all undefined)}} merged over block dirs."""
    out = {}
    for d in blocks:
        rows = {}
        for r in csv.DictReader(open(os.path.join(H, "runs", "j2live", d, "log.csv"))):
            rows.setdefault(r["tag"], []).append(r)
        for t, rs in rows.items():
            w = [r for r in rs if lo <= int(r["gen"]) <= hi]
            v = {}
            for k in keys:
                x = [num(r[k]) for r in w]
                v[k] = math.nan if all(math.isnan(y) for y in x) else float(np.nanmean(x))
            out[t] = v
    return out


def boot(x, seed=12345):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def paired(D, a1, a2, k, fill=None):
    ts = sorted(set(D[a1]) & set(D[a2]))
    x = []
    for t in ts:
        u, v = D[a1][t][k], D[a2][t][k]
        if fill is not None:
            u = fill if math.isnan(u) else u
            v = fill if math.isnan(v) else v
        if not (math.isnan(u) or math.isnan(v)):
            x.append(u - v)
    x = np.array(x)
    return dict(mean=float(x.mean()), ci=boot(x), n=len(x), pos=int((x > 0).sum())), x


def main():
    O = {}
    K4 = ["ret", "refuse", "steal_att", "rep_gap"]
    D4 = {a: late(None, K4, [f"e4g_{a}_b4g{b}" for b in range(6)]) for a in B4}
    for name, a1, a2, k in (("GC_minus_GN_ret", "GC", "GN", "ret"), ("GC_minus_GCshuf_ret", "GC", "GCshuf", "ret"),
                            ("G0_minus_GN_refuse", "G0", "GN", "refuse"), ("GC_minus_GN_refuse", "GC", "GN", "refuse"),
                            ("G0_minus_GN_steal", "G0", "GN", "steal_att"), ("GC_minus_GN_steal", "GC", "GN", "steal_att"),
                            ("GCC_minus_GC_rep", "GCC", "GC", "rep_gap")):
        O[name] = paired(D4, a1, a2, k)[0]
    D7 = {a: late(None, K4, [f"e4h_{a}_b7g{b}" for b in range(6)]) for a in ("GC", "GCfix", "GN")}
    for name, a1, a2, k in (("b7_GC_minus_GN_steal", "GC", "GN", "steal_att"), ("b7_GC_minus_GN_refuse", "GC", "GN", "refuse"),
                            ("b7_GC_minus_GN_ret", "GC", "GN", "ret")):
        O[name] = paired(D7, a1, a2, k)[0]
    # review 2: pooled on-vs-off rep_gap over the two registered replicates (G-2, F-3), post hoc
    x2 = paired(D4, "GC", "GN", "rep_gap")[1]; x3 = paired(D7, "GC", "GN", "rep_gap")[1]
    xp = np.concatenate([x2, x3])
    O["pooled_GC_minus_GN_rep_G2_F3"] = dict(mean=float(xp.mean()), ci=boot(xp), n=len(xp), pos=int((xp > 0).sum()))
    O["G6_undef_as_0"] = paired(D4, "GC", "GCC", "ret", fill=0.0)[0]
    O["G8_undef_as_0"] = paired(D4, "GN", "GCC", "ret", fill=0.0)[0]
    K3 = ["ret"]
    D3 = {a: late(None, K3, [f"e3c_{a}_b3s{b}" for b in range(3)]) for a in ("P", "PN", "PC", "RC")}
    O["ST2_P_minus_PN_undef_as_0"] = paired(D3, "P", "PN", "ret", fill=0.0)[0]
    st7, x7 = paired(D3, "PC", "RC", "ret")
    los = [boot(x7, seed=s)[0] for s in range(1, 201)]
    se = x7.std(ddof=1) / math.sqrt(len(x7))
    O["ST7_seed_sensitivity"] = dict(this_script_seed12345=st7, share_of_200_seeds_lower_gt_0=float(np.mean(np.array(los) > 0)),
                                     lower_range=[float(min(los)), float(max(los))],
                                     t_interval=[float(x7.mean() - 2.045 * se), float(x7.mean() + 2.045 * se)])
    # genome probe (final generation, Study 3)
    Z = np.load(os.path.join(H, "runs", "e4g_final_genomes.npz"))
    import sys
    sys.path.insert(0, os.path.join(H, "sim"))
    import e4g_sim as S
    probe = {}
    for a in B4:
        per = []
        for key in [k for k in Z.files if k.startswith(a + "_")]:
            G = Z[key].astype(float)
            n = len(G)
            base = np.tile([0.5, 0.0, 1.0, 1.0, 0.0, 0.0], (n, 1))
            lo, hi = base.copy(), base.copy()
            lo[:, 4], hi[:, 4] = -0.5, 0.5
            idx = np.arange(n)
            per.append(float((S.policy(G, idx, lo)[:, S.REF] - S.policy(G, idx, hi)[:, S.REF]).mean()))
        probe[a] = dict(mean=float(np.mean(per)), ci=boot(per), n=len(per))
    O["probe_refuse_badrep_minus_goodrep"] = probe
    # Study 1 calibration means and batch 3 early sharing
    cal = {}
    for d in ("calA_p0", "calA_p1"):
        rows = {}
        for r in csv.DictReader(open(os.path.join(H, "runs", "pilot", d, "log.csv"))):
            rows.setdefault(r["tag"], []).append(r)
        al = [np.nanmean([num(r["alive_end"]) for r in rs if int(r["gen"]) >= 200]) for rs in rows.values()]
        rt = [np.nanmean([num(r["ret"]) for r in rs if int(r["gen"]) >= 200]) for rs in rows.values()]
        cal[d] = dict(alive=float(np.mean(al)), ret=float(np.nanmean(rt)), n=len(al))
    O["cal_means"] = cal
    e = []
    for a in ("P", "PC", "PN", "PI", "RC", "PCshuf"):
        for b in range(3):
            for r in csv.DictReader(open(os.path.join(H, "runs", "j2live", f"e3c_{a}_b3s{b}", "log.csv"))):
                if int(r["gen"]) < 10:
                    e.append(num(r["ret"]))
    O["b3_ret_gen0_9"] = float(np.nanmean(e))
    json.dump(O, open(os.path.join(H, "runs", "p7_review.json"), "w"), indent=1)
    for k, v in O.items():
        print(k, json.dumps(v)[:200])


if __name__ == "__main__":
    main()
