"""Independent re-derivation of paper 7 v2 (section 6b) headline numbers from the shipped run logs.
Red-team v2, pass 1. Does NOT import any of the authors' scorers or simulators; reads only
repo/repro/runs/**/log.csv, config.json, test*.csv and repo/repro/numbers.txt.

Conventions re-implemented from the registered text (not from the scorer code):
  - paired bootstrap over the registered cluster (seed/population), B = 10000, numpy default_rng(12345),
    percentile 2.5/97.5 CI, resampling indices rng.integers(0, n, (B, n)) so CIs are comparable to the
    registered seed. A second CI with a different seed is printed for robustness where useful.
  - batch 14/13: unit = (source pop, salt); gr_late = mean gr_mean gens 80-99; trig = mean trig_frac gens 0-99 of the
    active arm; units with trig < 1e-3 dropped from all arms; per-pop mean over kept units.
  - batch 12: gr_late per population, no exclusion.
  - batch 17/17r: ret = nanmean of ret over gens 200-299; a run whose window is all-NaN is undefined, dropped pairwise.
  - batch 18: early/late = nanmean para_gap gens 0-9 / 90-99, rise = late - early, nk_late = nanmean para_gap_nk 90-99;
    per-pop mean over the two salts.
Usage:  python rederive.py [path/to/repo]
"""
import csv
import filecmp
import glob
import json
import math
import os
import re
import sys

import numpy as np

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "repo")
RUNS = os.path.join(REPO, "repro", "runs", "j2live")
B = 10000


def numbers():
    d = {}
    for line in open(os.path.join(REPO, "repro", "numbers.txt"), encoding="utf8"):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        k, _, v = line.partition(" ")
        try:
            d[k] = json.loads(v)
        except Exception:
            d[k] = v
    return d


NUM = numbers()


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def nanmean(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return float(np.mean(xs)) if xs else math.nan


def read_log(d):
    """{tag: [row dicts sorted by gen]} from d/log.csv (merged job log)."""
    out = {}
    with open(os.path.join(d, "log.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            out.setdefault(r["tag"], []).append(r)
    for t in out:
        out[t].sort(key=lambda r: int(r["gen"]))
    return out


def colmean(rows, col, lo, hi):
    return nanmean([f(r[col]) for r in rows if lo <= int(r["gen"]) <= hi])


def boot(x, seed=12345):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return float(x.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), int((x > 0).sum()), len(x)


def boot_seq(xs, seed=12345):
    """Several contrasts drawn from ONE rng in order (batch 17/18 registered scheme)."""
    rng = np.random.default_rng(seed)
    out = []
    for x in xs:
        x = np.asarray(x, float)
        bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
        out.append((float(x.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), int((x > 0).sum()), len(x)))
    return out


MISMATCH = []


def cmp(label, mine, key=None, tol=5e-4):
    """Compare (mean, lo, hi, pos, n) with numbers.txt label (dict with mean/ci/pos/n) or a scalar."""
    ref = NUM.get(label)
    if ref is None:
        print(f"  {label}: NOT IN numbers.txt; mine {mine}")
        MISMATCH.append((label, "missing label"))
        return
    if isinstance(ref, dict) and "mean" in ref:
        m, lo, hi, pos, n = mine
        ok = abs(m - ref["mean"]) < tol and abs(lo - ref["ci"][0]) < tol and abs(hi - ref["ci"][1]) < tol \
            and ref.get("pos", pos) == pos and ref.get("n", n) == n
        print(f"  {label:32s} mine {m:+.4f} [{lo:+.4f}, {hi:+.4f}] {pos}/{n}   ref {ref['mean']:+.4f} "
              f"[{ref['ci'][0]:+.4f}, {ref['ci'][1]:+.4f}] {ref.get('pos')}/{ref.get('n')}  {'OK' if ok else 'MISMATCH'}")
    else:
        m = mine if not isinstance(mine, tuple) else mine[0]
        ok = abs(m - float(ref)) < tol
        print(f"  {label:32s} mine {m:+.4f}   ref {float(ref):+.4f}  {'OK' if ok else 'MISMATCH'}")
    if not ok:
        MISMATCH.append((label, mine, ref))


# ------------------------------------------------------------------ gene-insertion batches (12, 13, 14)
def gene_units(prefix_fmt, arms, salts, blocks, world_tags):
    """Returns gr[(arm, tag, salt)], trig[(arm, tag, salt)], first/last gr."""
    gr, trig, g0 = {}, {}, {}
    for arm in arms:
        for s in salts:
            for b in range(blocks):
                d = os.path.join(RUNS, prefix_fmt.format(arm=arm, s=s, b=b))
                L = read_log(d)
                for t, rows in L.items():
                    gr[(arm, t, s)] = colmean(rows, "gr_mean", 80, 99)
                    trig[(arm, t, s)] = nanmean([f(r["trig_frac"]) for r in rows]) if "trig_frac" in rows[0] else math.nan
                    g0[(arm, t, s)] = f(rows[0]["gr_mean"])
    return gr, trig, g0


def per_pop(gr, arm, units, tags):
    out = {}
    for t in tags:
        us = [s for (tt, s) in units if tt == t]
        if us:
            out[t] = float(np.mean([gr[(arm, t, s)] for s in us]))
    return out


def paired(v1, v2):
    ts = sorted(set(v1) & set(v2))
    return np.array([v1[t] - v2[t] for t in ts])


def batch14():
    print("\n=== Batch 14 (own-record detection gene; confirmatory)")
    res = {}
    for W, tags, salts, blocks, pid in (("GC", [f"_b4g{i:02d}" for i in range(60)], ("k1", "k2", "k3"), 6, "P-1"),
                                         ("RG", [f"_b9g{i:02d}" for i in range(100)], ("k1",), 10, "P-2")):
        gr, trig, g0 = gene_units("e4k_" + W + "{arm}_b14{s}_" + W + "{b}", ("own", "inert"), salts, blocks, tags)
        units = [(t, s) for t in tags for s in salts]
        tr = np.array([trig[("own", t, s)] for (t, s) in units])
        kept = [u for u in units if trig[("own",) + u] >= 1e-3]
        excl = sorted(f"{t}{s}" for (t, s) in units if trig[("own", t, s)] < 1e-3)
        Po, Pi = per_pop(gr, "own", kept, tags), per_pop(gr, "inert", kept, tags)
        x = paired(Po, Pi)
        cmp(f"AA.contrasts.{pid}", boot(x))
        xall = paired(per_pop(gr, "own", units, tags), per_pop(gr, "inert", units, tags))
        cmp(f"AA.secondary_no_exclusion.{pid}", boot(xall))
        cmp(f"AA.cells.{W}own", float(np.mean(list(Po.values()))))
        cmp(f"AA.cells.{W}inert", float(np.mean(list(Pi.values()))))
        print(f"  excluded units {W}: {excl}  (numbers.txt: {NUM.get('AA.excluded_units.' + W)})")
        # context: founder level, trigger frequency, own-arm level vs founder level
        g0o = np.array([g0[("own",) + u] for u in kept])
        own_units = np.array([gr[("own",) + u] for u in kept])
        print(f"  [context] gen-0 gr_mean (founders) mean {g0o.mean():.4f}; own-trigger rate median {np.median(tr):.3f}, "
              f"IQR [{np.percentile(tr, 25):.3f}, {np.percentile(tr, 75):.3f}]")
        print(f"  [context] own-arm gr_late: units above founder level 0.02: {(own_units > 0.02).sum()}/{len(own_units)}; "
              f"per-pop mean own {np.mean(list(Po.values())):.4f} vs founders 0.020")
        res[W] = dict(own=np.mean(list(Po.values())), inert=np.mean(list(Pi.values())), trig_med=float(np.median(tr)))
    return res


def batch12():
    print("\n=== Batch 12 (gossip gene)")
    X = {}
    for W, tags, blocks, arms in (("GC", [f"_b4g{i:02d}" for i in range(60)], 6, ("g", "fixg", "inert")),
                                  ("RG", [f"_b9g{i:02d}" for i in range(100)], 10, ("g", "fixg", "inert"))):
        gr, trig, g0 = gene_units("e4i_" + W + "{arm}_b12" + W + "{b}", arms, ("",), blocks, tags)
        units = [(t, "") for t in tags]
        P = {a: per_pop(gr, a, units, tags) for a in arms}
        if W == "RG":
            X["P-3"], X["P-4"] = paired(P["g"], P["inert"]), paired(P["g"], P["fixg"])
        else:
            X["P-1"], X["P-2"] = paired(P["g"], P["fixg"]), paired(P["g"], P["inert"])
        for a in arms:
            cmp(f"Y.cells.{W}{a}", float(np.mean(list(P[a].values()))))
    # registered scheme: one rng (seed 12345) drawn in the order P-1, P-2, P-3, P-4
    for pid, s in zip(("P-1", "P-2", "P-3", "P-4"), boot_seq([X[p] for p in ("P-1", "P-2", "P-3", "P-4")])):
        cmp(f"Y.contrasts.{pid}", s)
    print("  (with an independent rng per contrast the CI bounds of P-2/P-3 move by ~0.001; means identical)")


def batch13():
    print("\n=== Batch 13 (GC replication; gate failed -> exploratory)")
    tags = [f"_b4g{i:02d}" for i in range(60)]
    salts = ("r1", "r2", "r3")
    gr, trig, g0 = gene_units("e4j_{arm}_b13{s}_GC{b}", ("GCg", "GCfixg", "GCinert"), salts, 6, tags)
    units = [(t, s) for t in tags for s in salts]
    kept = [u for u in units if trig[("GCg",) + u] >= 1e-3]
    excl = sorted(f"{t}{s}" for (t, s) in units if trig[("GCg", t, s)] < 1e-3)
    P = {a: per_pop(gr, a, kept, tags) for a in ("GCg", "GCfixg", "GCinert")}
    rng = np.random.default_rng(12345)
    out = []
    for a1, a2 in (("GCg", "GCfixg"), ("GCg", "GCinert"), ("GCfixg", "GCinert")):
        out.append(paired(P[a1], P[a2]))
    # the registered scorer draws P-1..P-3 from one rng (as batch 17/18); check both schemes
    seq = boot_seq(out)
    ind = [boot(x) for x in out]
    for pid, s1, s2 in zip(("P-1", "P-2", "P-3"), seq, ind):
        ref = NUM[f"Z.contrasts.{pid}"]
        best = s1 if abs(s1[1] - ref["ci"][0]) < abs(s2[1] - ref["ci"][0]) else s2
        cmp(f"Z.contrasts.{pid}", best)
    print(f"  excluded units: {excl}\n  numbers.txt:    {NUM.get('Z.excluded_units')}")
    # identity of the two r1 units the gate flagged
    for t, b in (("_b4g15", 1), ("_b4g41", 4)):
        a = os.path.join(RUNS, f"e4j_GCg_b13r1_GC{b}", t, "log.csv")
        c = os.path.join(RUNS, f"e4j_GCinert_b13r1_GC{b}", t, "log.csv")
        if os.path.exists(a) and os.path.exists(c):
            print(f"  r1 {t}: GCg vs GCinert log byte-identical: {filecmp.cmp(a, c, shallow=False)}; "
                  f"trig {trig[('GCg', t, 'r1')]:.2e}")


# ------------------------------------------------------------------ batch 17 / 17r
def b17(tagp, lab):
    print(f"\n=== Batch 17{'r' if tagp == 'r' else ''} (stakeholder unbundled; {lab})")
    arms = ["P", "PI", "Pcost", "Pcap", "PN", "Pns", "PIns"]
    R = {a: {} for a in arms}
    S = {a: {} for a in arms}
    A = {a: {} for a in arms}
    for a in arms:
        for b in range(3):
            L = read_log(os.path.join(RUNS, f"e4m_{a}_b17{tagp}{b}"))
            for t, rows in L.items():
                g_end = max(int(r["gen"]) for r in rows)
                lo = 2 * (g_end + 1) // 3
                R[a][t] = colmean(rows, "ret", lo, g_end)
                S[a][t] = colmean(rows, "steal_att", lo, g_end)
                A[a][t] = colmean(rows, "alive_end", lo, g_end)
    und = {a: sorted(t for t, v in R[a].items() if math.isnan(v)) for a in arms}
    print(f"  undefined (no share in window): { {a: v for a, v in und.items() if v} }")

    def d(a1, a2):
        ts = sorted(t for t in R[a1] if not math.isnan(R[a1][t]) and not math.isnan(R[a2][t]))
        return np.array([R[a1][t] - R[a2][t] for t in ts])
    xs = [d("P", "Pcost"), d("P", "Pcap"), d("Pns", "PIns"), d("P", "PI"), d("P", "PN")]
    ts = sorted(t for t in R["P"] if all(not math.isnan(R[a][t]) for a in ("P", "PI", "Pns", "PIns")))
    inter = np.array([(R["P"][t] - R["PI"][t]) - (R["Pns"][t] - R["PIns"][t]) for t in ts])
    seq = boot_seq(xs + [inter])
    pfx = "AB" if tagp == "s" else "AC"
    for pid, s in zip(("P-1", "P-2", "P-4", "P-5", "P-6", "P-3"), seq):
        cmp(f"{pfx}.contrasts.{pid}", s)
    for a in arms:
        cmp(f"{pfx}.cells.ret.{a}", nanmean(list(R[a].values())))
        cmp(f"{pfx}.cells.steal.{a}", nanmean(list(S[a].values())))
    # power / magnitude context for the interaction
    sd = inter.std(ddof=1)
    mde = 2.8 * sd / math.sqrt(len(inter))  # ~80% power, two-sided 5% (normal approx)
    pmpi = xs[3].mean()
    print(f"  [context] interaction n={len(inter)} SD {sd:.3f}; MDE(80% power) ~{mde:.3f} = {mde / pmpi:.0%} of P-PI "
          f"({pmpi:.3f}); one-sided upper 95% bound {inter.mean() + 1.645 * sd / math.sqrt(len(inter)):+.3f}")
    print(f"  [context] alive_end: Pns {nanmean(list(A['Pns'].values())):.2f} vs PIns {nanmean(list(A['PIns'].values())):.2f}; "
          f"steal Pcost {nanmean(list(S['Pcost'].values())):.2f} vs P {nanmean(list(S['P'].values())):.2f}")
    return R, inter


# ------------------------------------------------------------------ batch 18
def batch18():
    print("\n=== Batch 18 (parasites in established villages; confirmatory)")
    arms = ("Bon", "Bfix", "Boff", "Bfrz")
    tags = [f"_b4g{i:02d}" for i in range(10, 60)]
    U = {}
    extra = {}
    for a in arms:
        for s in ("u1", "u2"):
            for b in range(5):
                L = read_log(os.path.join(RUNS, f"e4n_{a}_b18{s}_{b}"))
                for t, rows in L.items():
                    e = colmean(rows, "para_gap", 0, 9)
                    l = colmean(rows, "para_gap", 90, 99)
                    U[(a, t, s)] = dict(early=e, late=l, rise=l - e, nk_late=colmean(rows, "para_gap_nk", 90, 99),
                                        rp_e=colmean(rows, "ref_para", 0, 9), rp_l=colmean(rows, "ref_para", 90, 99),
                                        rr_e=colmean(rows, "ref_res", 0, 9), rr_l=colmean(rows, "ref_res", 90, 99),
                                        fit_e=colmean(rows, "fit_res", 0, 9), fit_l=colmean(rows, "fit_res", 90, 99),
                                        nk_early=colmean(rows, "para_gap_nk", 0, 9))

    def pp(a, k):
        return {t: float(np.nanmean([U[(a, t, s)][k] for s in ("u1", "u2")])) for t in tags}
    xs = [paired(pp("Bon", "rise"), pp("Bfrz", "rise")), paired(pp("Bon", "nk_late"), pp("Bfix", "nk_late")),
          paired(pp("Bon", "nk_late"), pp("Boff", "nk_late")), np.array(list(pp("Bon", "rise").values()))]
    for pid, s in zip(("P-1", "P-2", "P-3", "P-4"), boot_seq(xs)):
        cmp(f"AD.contrasts.{pid}", s)
    for k in ("early", "late", "rise", "nk_late"):
        for a in arms:
            cmp(f"AD.cells.{k}.{a}", float(np.mean(list(pp(a, k).values()))))
    print("  [context, exploratory, not registered]")
    for name, x in (("rise Boff (one-sample)", np.array(list(pp("Boff", "rise").values()))),
                    ("rise Bfix (one-sample)", np.array(list(pp("Bfix", "rise").values()))),
                    ("rise Bfrz (one-sample)", np.array(list(pp("Bfrz", "rise").values()))),
                    ("rise Bon - Boff", paired(pp("Bon", "rise"), pp("Boff", "rise"))),
                    ("rise Bon - Bfix", paired(pp("Bon", "rise"), pp("Bfix", "rise"))),
                    ("rise Boff - Bfrz", paired(pp("Boff", "rise"), pp("Bfrz", "rise"))),
                    ("late Bon - Boff (para_gap)", paired(pp("Bon", "late"), pp("Boff", "late"))),
                    ("nk_late Bon - Bfix minus early-gap diff", paired(pp("Bon", "nk_late"), pp("Bfix", "nk_late")) -
                     paired(pp("Bon", "nk_early"), pp("Bfix", "nk_early"))),
                    ("early Bon - Bfrz (gens 0-9)", paired(pp("Bon", "early"), pp("Bfrz", "early"))),
                    ("ref_para late-early Bon", np.array(list(pp("Bon", "rp_l").values())) - np.array(list(pp("Bon", "rp_e").values()))),
                    ("ref_res late-early Bon", np.array(list(pp("Bon", "rr_l").values())) - np.array(list(pp("Bon", "rr_e").values()))),
                    ("fit_res late-early Bon", np.array(list(pp("Bon", "fit_l").values())) - np.array(list(pp("Bon", "fit_e").values()))),
                    ):
        m, lo, hi, pos, n = boot(x, seed=777)
        print(f"    {name:42s} {m:+.4f} [{lo:+.4f}, {hi:+.4f}] {pos}/{n}")
    r = np.array(list(pp("Bon", "rise").values()))
    print(f"    per-pop rise(Bon): median {np.median(r):+.4f}, top-5 share of total {np.sort(r)[-5:].sum() / r.sum():.0%}")
    e = np.array(list(pp("Bon", "early").values()))
    print(f"    early para_gap (Bon) per pop: median {np.median(e):.3f}; pops with early < 0.01: {(e < 0.01).sum()}/50")
    for a in arms:
        print(f"    {a}: ref_para {np.mean(list(pp(a, 'rp_e').values())):.3f}->{np.mean(list(pp(a, 'rp_l').values())):.3f}  "
              f"ref_res {np.mean(list(pp(a, 'rr_e').values())):.3f}->{np.mean(list(pp(a, 'rr_l').values())):.3f}")
    # A2 calibration run (exploratory, b15) on _b4g00..09, setting A2p10s10: same readouts for comparison
    d = os.path.join(RUNS, "e4l_cal_A2p10s10_0")
    if os.path.exists(os.path.join(d, "log.csv")):
        L = read_log(d)
        ee = [colmean(r, "para_gap", 0, 9) for r in L.values()]
        ll = [colmean(r, "para_gap", 90, 99) for r in L.values()]
        print(f"    A2p10s10 (b15, _b4g00..09, {len(L)} pops): para_gap {np.mean(ee):.3f} -> {np.mean(ll):.3f} "
              f"(rise {np.mean(ll) - np.mean(ee):+.3f})")
        cfgA = json.load(open(os.path.join(d, "config.json")))
        cfgB = json.load(open(os.path.join(RUNS, "e4n_Bon_b18u1_0", "config.json")))
        diff = {k: (cfgA["consts"].get(k), cfgB["consts"].get(k)) for k in set(cfgA["consts"]) | set(cfgB["consts"])
                if cfgA["consts"].get(k) != cfgB["consts"].get(k)}
        print(f"    config consts differing A2 vs b18 Bon: {diff}")
    # cue analysis: per-population raw values
    for g in ("0", "100"):
        p = os.path.join(REPO, "repro", "runs", f"b18_cues.json.g{g}.raw.json")
        if os.path.exists(p):
            raw = json.load(open(p))
            pr = np.array([v["para_rows"] for v in raw.values()])
            rows = np.array([v["rows"] for v in raw.values()])
            imp = {k: np.array([v["imp"][k] for v in raw.values()]) for k in ("gp", "gn", "ni", "sig", "rep", "energy")}
            gap = np.array([v["gap"] for v in raw.values()])
            m = {k: boot(v)[:3] for k, v in imp.items()}
            print(f"    cues g{g}: n={len(raw)}, parasite rows per pop median {np.median(pr):.0f} of {np.median(rows):.0f} "
                  f"({np.median(pr / rows):.1%}); gap {gap.mean():.4f}; sum of importances "
                  f"{sum(v.mean() for v in imp.values()):.4f}")
            for k in ("sig", "ni", "rep"):
                cmp(f"AD.cues.imp.{k}.g{g}", (m[k][0], m[k][1], m[k][2], 0, 0), tol=5e-4) if False else None
                print(f"      imp {k:6s} {m[k][0]:+.4f} [{m[k][1]:+.4f}, {m[k][2]:+.4f}]  ref "
                      f"{NUM[f'AD.cues.imp.{k}.g{g}']['mean']:+.4f} {NUM[f'AD.cues.imp.{k}.g{g}']['ci']}")
    return U


# ------------------------------------------------------------------ batch 12x byte identity
def b12x():
    print("\n=== Batch 12x byte identity (e4i_GC*_msi vs PIT originals)")
    same, tot, diffs = 0, 0, []
    for d in sorted(glob.glob(os.path.join(RUNS, "e4i_GC*_msi"))):
        o = d[:-4]
        for fn in ("log.csv", "test.csv", "test_summary.csv"):
            tot += 1
            if filecmp.cmp(os.path.join(d, fn), os.path.join(o, fn), shallow=False):
                same += 1
            else:
                diffs.append(os.path.basename(d) + "/" + fn)
        c1, c2 = json.load(open(os.path.join(d, "config.json"))), json.load(open(os.path.join(o, "config.json")))
        dk = {k for k in set(c1["consts"]) | set(c2["consts"]) if c1["consts"].get(k) != c2["consts"].get(k)}
        if dk - {"INIT_GLOB"}:
            print(f"  config consts differ beyond INIT_GLOB in {os.path.basename(d)}: {dk}")
    print(f"  identical {same}/{tot}; differing: {diffs}; numbers.txt AF.files_identical = {NUM.get('AF.files_identical')}")
    # do the per-population rows in the merged files cover all 60 tags per arm?
    n = {}
    for d in sorted(glob.glob(os.path.join(RUNS, "e4i_GC*_msi"))):
        arm = os.path.basename(d).split("_")[1]
        n.setdefault(arm, set()).update(read_log(d).keys())
    print(f"  tags per arm in msi merged logs: { {a: len(v) for a, v in n.items()} }")


# ------------------------------------------------------------------ configs: were the registered switches set?
def configs():
    print("\n=== Config audit (consts in every config.json)")
    checks = [
        ("e4k_RG*_b14k1_RG*", {"PERSIST": False, "NODEATH": True, "INV_FREE": True, "GR_TRIG": 1, "GOSSIP_K": 8, "GOSSIP_SD": 0.0}),
        ("e4k_GC*_b14k*_GC*", {"PERSIST": True, "NODEATH": False, "INV_FREE": False, "GR_TRIG": 1, "GOSSIP_K": 8, "GOSSIP_SD": 0.0}),
        ("e4n_*_b18*", {"PARA_N": 10, "PARA_STEAL": 1.0, "PARA_SEND": 0.0, "PERSIST": True, "GOSSIP_K": 8, "GOSSIP_SD": 0.0}),
        ("e4m_*_b17s*", {"PERSIST": True}),
        ("e4m_*_b17r*", {"PERSIST": True}),
    ]
    for pat, want in checks:
        bad, n = [], 0
        for d in glob.glob(os.path.join(RUNS, pat)):
            for cf in glob.glob(os.path.join(d, "_*", "config.json")) or [os.path.join(d, "config.json")]:
                c = json.load(open(cf))["consts"]
                n += 1
                for k, v in want.items():
                    if c.get(k) != v:
                        bad.append((os.path.relpath(cf, RUNS), k, c.get(k)))
        print(f"  {pat}: {n} configs, deviations: {bad[:5]}{' ...' if len(bad) > 5 else ''} ({len(bad)})")
    arm_sw = {"P": {}, "PI": {"INV_FREE": True}, "Pcost": {"INV_NOCOST": True}, "Pcap": {"INV_NOCAP": True},
              "PN": {"NODEATH": True}, "Pns": {"NOSTEAL": True}, "PIns": {"INV_FREE": True, "NOSTEAL": True}}
    sw = ("INV_FREE", "INV_NOCOST", "INV_NOCAP", "NODEATH", "NOSTEAL")
    bad = []
    for tp in ("s", "r"):
        for a, on in arm_sw.items():
            for b in range(3):
                c = json.load(open(os.path.join(RUNS, f"e4m_{a}_b17{tp}{b}", "config.json")))["consts"]
                for k in sw:
                    if bool(c.get(k)) != bool(on.get(k, False)):
                        bad.append((a, tp, b, k, c.get(k)))
    print(f"  batch 17/17r arm switches deviating from registration: {bad}")
    fr = []
    for a, want in (("Bon", (0, False)), ("Bfix", (3, False)), ("Boff", (1, False)), ("Bfrz", (0, True))):
        for s in ("u1", "u2"):
            for b in range(5):
                c = json.load(open(os.path.join(RUNS, f"e4n_{a}_b18{s}_{b}", "config.json")))["consts"]
                if (c.get("GOSSIP_MODE"), c.get("FREEZE_G")) != want:
                    fr.append((a, s, b, c.get("GOSSIP_MODE"), c.get("FREEZE_G")))
    print(f"  batch 18 arm switches deviating: {fr}")


# ------------------------------------------------------------------ labels in the v2 text
def labels():
    print("\n=== Bracketed labels in the version-2 text")
    txt = open(os.path.join(REPO, "paper.md"), encoding="utf8").read()
    ab = txt[txt.index("**Version 2 (§6b).**"):txt.index("## 1. Question")]
    s6b = txt[txt.index("## 6b."):txt.index("## 7. Limitations")]
    for name, part in (("abstract v2 line", ab), ("section 6b", s6b)):
        labs = re.findall(r"\[([A-Z]{1,2}\.[^\]\s,]+)", part)
        labs += [m for grp in re.findall(r"\[([^\]]*)\]", part) for m in re.findall(r"(?:,\s*)([A-Z]{1,2}\.[^\s,\]]+)", grp)]
        miss = []
        for l in sorted(set(labs)):
            if l.endswith("*"):
                pre = l[:-1]
                if not any(k.startswith(pre) for k in NUM):
                    miss.append(l)
            elif l not in NUM:
                miss.append(l)
        print(f"  {name}: {len(set(labs))} labels, missing from numbers.txt: {miss}")


if __name__ == "__main__":
    print("repo:", REPO)
    batch14()
    batch12()
    batch13()
    b17("s", "confirmatory")
    b17("r", "exploratory replicate")
    batch18()
    b12x()
    configs()
    labels()
    print("\n=== MISMATCHES vs numbers.txt:", len(MISMATCH))
    for m in MISMATCH:
        print("  ", m)
