"""Independent re-derivation of paper.md headline numbers from the shipped CSVs (red-team, p7).

Reads only repo/repro/runs/**. Runs no simulator. Written from the readout definitions in the prereg files, not by
importing the authors' scorers. Bootstrap: own RNG (seed 20261202, B 10000, percentile) so CIs are expected to match
the authors' to about +-0.003 (Monte Carlo), means exactly.

    python rederive.py [path/to/repo] [--json]    -> prints a report to stdout (writes no files)
"""
import glob
import json
import os
import re
import sys

import csv
import math

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_pos = [a for a in sys.argv[1:] if not a.startswith("--")]
REPO = _pos[0] if _pos else os.path.join(HERE, "repo")
RUNS = os.path.join(REPO, "repro", "runs")
J = os.path.join(RUNS, "j2live")
OUT = {}
B = 10000


def boot(x, seed=20261202):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def summ(x):
    x = np.asarray(x, float)
    return dict(mean=float(x.mean()), ci=boot(x), n=int(len(x)), pos=int((x > 0).sum()))


def fmt(d):
    s = f"{d['mean']:+.4f} [{d['ci'][0]:+.4f}, {d['ci'][1]:+.4f}] n={d['n']}"
    return s + (f" pos={d['pos']}" if "pos" in d else "")


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def read_csv(path):
    return list(csv.DictReader(open(path, newline="")))


class Frame(dict):
    """tag -> {column: float}. col(c) returns {tag: value}."""
    def col(self, c):
        return {t: v.get(c, math.nan) for t, v in self.items()}


def nanmean_or_nan(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return float(np.mean(xs)) if xs else math.nan


def load_arm(pattern, village_only=True):
    """Per tag: late-window (gen >= 200) nanmean of every log column (NaN if all NaN), and zoo disc at the last gen."""
    rows = Frame()
    for d in sorted(glob.glob(os.path.join(J, pattern))):
        L = read_csv(os.path.join(d, "log.csv"))
        T = read_csv(os.path.join(d, "test.csv"))
        by = {}
        for r in L:
            by.setdefault(r["tag"], []).append(r)
        for tag, g in by.items():
            gmax = max(int(r["gen"]) for r in g)
            assert gmax == 299, (d, tag, gmax)
            late = [r for r in g if int(r["gen"]) >= 200 and (not village_only or r.get("world", "A") == "A")]
            cols = [c for c in g[0] if c not in ("tag", "gen", "world")]
            m = {c: nanmean_or_nan([fnum(r[c]) for r in late]) for c in cols}
            tt = [r for r in T if r["tag"] == tag and r["pop"] == "evolved" and r["cond"] == "normal"]
            tg = max(int(r["gen"]) for r in tt)
            t = {r["type"]: fnum(r["send"]) for r in tt if int(r["gen"]) == tg}
            m["disc"] = t["honest"] - (t["fake"] + t["alld"]) / 2
            rows[tag] = m
    return rows


def diffs(A, Bf, col):
    a, b = A.col(col), Bf.col(col)
    return np.array([a[t] - b[t] for t in sorted(set(a) & set(b)) if not math.isnan(a[t] - b[t])])


def paired(A, Bf, col):
    return summ(diffs(A, Bf, col))


def undefined(A, col):
    return [t for t, v in A.col(col).items() if math.isnan(v)]


def cell(A, col):
    x = np.array([v for v in A.col(col).values() if not math.isnan(v)])
    d = summ(x); d.pop("pos")
    return d


def hit(c, thr=0.0):
    return c["mean"] > thr and c["ci"][0] > 0


# ----------------------------------------------------------------- Study 2 (batch 3)
def study2():
    arms = {a: load_arm(f"e3c_{a}_b3s?") for a in ["P", "PC", "PN", "PI", "RC", "PCshuf"]}
    for a, df in arms.items():
        assert len(df) == 30, (a, len(df))
    s = {}
    s["ST-1"] = paired(arms["P"], arms["PC"], "ret")
    s["ST-2"] = paired(arms["P"], arms["PN"], "ret")
    s["ST-3"] = paired(arms["P"], arms["PI"], "ret")
    s["ST-4"] = cell(arms["PC"], "detect_gap_fam")
    s["ST-5"] = paired(arms["PC"], arms["P"], "disc")
    s["ST-6"] = paired(arms["PC"], arms["PCshuf"], "ret")
    s["ST-7"] = paired(arms["PC"], arms["RC"], "ret")
    verd = {"ST-1": hit(s["ST-1"]), "ST-2": s["ST-2"]["ci"][1] < 0.05, "ST-3": hit(s["ST-3"]),
            "ST-4": hit(s["ST-4"], 0.02), "ST-5": hit(s["ST-5"]), "ST-6": hit(s["ST-6"]), "ST-7": hit(s["ST-7"])}
    print("\n== Study 2 (batch 3), 30 paired seeds")
    for k, v in s.items():
        print(f"  {k}: {fmt(v)}  -> {'HIT' if verd[k] else 'miss'}")
    print("  undefined ret:", [f"{a}{t}" for a, df in arms.items() for t in undefined(df, 'ret')])
    cells = {}
    for col in ("ret", "detect_gap_fam", "disc", "steal_att", "refuse", "alive_end"):
        cells[col] = {a: round(cell(df, col)["mean"], 4) for a, df in arms.items()}
        print(f"  cell {col}: {cells[col]}")
    # ST-7 sensitivity: how close to the line is it? (bootstrap-seed spread of the CI lower bound)
    x = diffs(arms["PC"], arms["RC"], "ret")
    lows = [boot(x, seed)[0] for seed in range(200)]
    print(f"  ST-7 CI lower bound over 200 bootstrap seeds: min {min(lows):+.4f}, max {max(lows):+.4f}, "
          f"share > 0: {np.mean(np.array(lows) > 0):.2f}")
    # ST-3 confound: PI changes survival too
    print("  P vs PI alive_end:", round(cell(arms["P"], "alive_end")["mean"], 3), round(cell(arms["PI"], "alive_end")["mean"], 3))
    OUT["study2"] = dict(contrasts=s, verdicts=verd, cells=cells, st7_low_share_pos=float(np.mean(np.array(lows) > 0)))
    return arms


# ----------------------------------------------------------------- Study 3 (batch 4)
def study3():
    arms = {a: load_arm(f"e4g_{a}_b4g?") for a in ["G0", "GN", "GC", "GCshuf", "GCC", "GNC"]}
    for a, df in arms.items():
        assert len(df) == 60, (a, len(df))
    # arm configs as actually run
    for a in arms:
        sets = set()
        for d in glob.glob(os.path.join(J, f"e4g_{a}_b4g?")):
            c = json.load(open(os.path.join(d, "config.json")))
            k = c["consts"]
            sets.add((tuple(c["set"]), k["GOSSIP_K"], k["GOSSIP_SD"], k["GOSSIP_MODE"], k["NODEATH"], k["INV_FREE"], k["PERSIST"]))
        print(f"  config {a}: {sets}")
    A = arms
    g = {"G-1": paired(A["GC"], A["GCshuf"], "rep_gap"), "G-2": paired(A["GC"], A["GN"], "rep_gap"),
         "G-3": paired(A["G0"], A["GN"], "rep_gap"), "G-4": paired(A["GC"], A["G0"], "rep_gap"),
         "G-5": cell(A["GC"], "detect_gap_fam"), "G-6": paired(A["GC"], A["GCC"], "ret"),
         "G-7": paired(A["GCC"], A["GNC"], "ret"), "G-8": paired(A["GN"], A["GCC"], "ret"),
         "G-9": paired(A["GC"], A["GN"], "disc")}
    verd = {k: hit(v, 0.02 if k == "G-5" else 0.0) for k, v in g.items()}
    print("\n== Study 3 (batch 4), 60 paired seeds")
    for k, v in g.items():
        print(f"  {k}: {fmt(v)}  -> {'HIT' if verd[k] else 'miss'}")
    und = {col: [f"{a}{t}" for a, df in A.items() for t in undefined(df, col)]
           for col in ("rep_gap", "ret", "detect_gap_fam", "disc")}
    print("  undefined:", {k: (len(v), v) for k, v in und.items()})
    cells = {}
    for col in ("rep_gap", "ret", "refuse", "steal_att", "alive_end", "detect_gap_fam", "disc", "badrep_frac", "send"):
        cells[col] = {a: cell(df, col) for a, df in A.items()}
        print(f"  cell {col}: " + ", ".join(f"{a} {v['mean']:.3f} [{v['ci'][0]:.3f},{v['ci'][1]:.3f}]" for a, v in cells[col].items()))
    # post hoc paired checks of claims the text makes without a test
    ph = {
        "ret GC-GN (does removing gossip 'cost nothing'?)": paired(A["GC"], A["GN"], "ret"),
        "ret G0-GN": paired(A["G0"], A["GN"], "ret"),
        "ret GC-GCshuf (wrong-agent gossip and sharing)": paired(A["GC"], A["GCshuf"], "ret"),
        "ret GN-GCshuf": paired(A["GN"], A["GCshuf"], "ret"),
        "refuse G0-GN": paired(A["G0"], A["GN"], "refuse"),
        "refuse GC-GN": paired(A["GC"], A["GN"], "refuse"),
        "refuse GCshuf-GN": paired(A["GCshuf"], A["GN"], "refuse"),
        "refuse GC-GCshuf": paired(A["GC"], A["GCshuf"], "refuse"),
        "steal_att G0-GN": paired(A["G0"], A["GN"], "steal_att"),
        "steal_att GC-GN": paired(A["GC"], A["GN"], "steal_att"),
        "steal_att GCshuf-GN": paired(A["GCshuf"], A["GN"], "steal_att"),
        "alive_end GN-GC": paired(A["GN"], A["GC"], "alive_end"),
        "rep_gap GCC-GC (link cut raises rep_gap)": paired(A["GCC"], A["GC"], "rep_gap"),
        "G-8 identity check: (GC-GCC)-(GC-GN)": None,
    }
    gc, gcc, gn = A["GC"].col("ret"), A["GCC"].col("ret"), A["GN"].col("ret")
    x = np.array([(gc[t] - gcc[t]) - (gc[t] - gn[t]) for t in gc])
    ph["G-8 identity check: (GC-GCC)-(GC-GN)"] = summ(x[~np.isnan(x)])
    print("  -- post hoc paired (not registered):")
    for k, v in ph.items():
        print(f"    {k}: {fmt(v)}")
    # rep_gap as a readout: is it tracking overall refusal level rather than gossip use?
    def corr(arm_names):
        xs, ys = [], []
        for a in arm_names:
            for t, v in A[a].items():
                if not (math.isnan(v["rep_gap"]) or math.isnan(v["refuse"])):
                    xs.append(v["rep_gap"]); ys.append(v["refuse"])
        return float(np.corrcoef(xs, ys)[0, 1])
    r = corr(list(A))
    print(f"  corr(rep_gap, refuse) across all 6x60 runs: {r:+.3f}")
    r2 = corr(["G0", "GN", "GC", "GCshuf"])
    print(f"  corr(rep_gap, refuse) in link-intact arms: {r2:+.3f}")
    for a in A:
        print(f"  corr(rep_gap, refuse) within {a}: {corr([a]):+.3f}")
    # G-1 power: smallest effect the CI excludes
    print(f"  G-1 CI upper bound {g['G-1']['ci'][1]:+.4f} vs mean refusal in GC {cells['refuse']['GC']['mean']:.3f}")
    OUT["study3"] = dict(contrasts=g, verdicts=verd, undefined=und,
                         cells={c: {a: v["mean"] for a, v in d.items()} for c, d in cells.items()}, posthoc=ph,
                         corr_rep_refuse=r)
    return arms


# ----------------------------------------------------------------- Study 1 (batch 2, E3b) + calibration
def study1():
    print("\n== Study 1 (E3b, exploratory)")
    res = {}
    for setting in ("e3b", "e3b5"):
        res[setting] = {}
        for arm in ("A", "B", "C", "Ashuf", "Bshuf", "Anc"):
            disc, rdisc, expl, fd, pay, rexpl = [], [], [], [], [], []
            dgf, alive = [], []
            for d in sorted(glob.glob(os.path.join(J, f"{setting}_{arm}_b2t?"))):
                T = read_csv(os.path.join(d, "test.csv"))
                S = read_csv(os.path.join(d, "test_summary.csv"))
                L = read_csv(os.path.join(d, "log.csv"))
                for tag in sorted({r["tag"] for r in T}):
                    for pop, sink, esink in (("evolved", disc, expl), ("random", rdisc, rexpl)):
                        tt = [r for r in T if r["tag"] == tag and r["pop"] == pop and r["cond"] == "normal"]
                        tg = max(int(r["gen"]) for r in tt)
                        t = {r["type"]: fnum(r["send"]) for r in tt if int(r["gen"]) == tg}
                        sink.append(t["honest"] - (t["fake"] + t["alld"]) / 2)
                        ss = [r for r in S if r["tag"] == tag and r["pop"] == pop and r["cond"] == "normal"]
                        sg = max(int(r["gen"]) for r in ss)
                        srow = [r for r in ss if int(r["gen"]) == sg][0]
                        esink.append(fnum(srow["exploit"]))
                        if pop == "evolved":
                            fd.append(fnum(srow["false_distrust"])); pay.append(fnum(srow["pay_all"]))
                    lt = [r for r in L if r["tag"] == tag and int(r["gen"]) >= 200 and r["world"] == "A"]
                    if lt:
                        dgf.append(nanmean_or_nan([fnum(r["detect_gap_fam"]) for r in lt]))
                        alive.append(nanmean_or_nan([fnum(r["alive_end"]) for r in lt]))
            res[setting][arm] = dict(disc=summ(disc), exploit=float(np.mean(expl)), fd=float(np.mean(fd)),
                                     pay=float(np.mean(pay)), rand_exploit=float(np.mean(rexpl)),
                                     rand_disc=float(np.mean(rdisc)))
            line = (f"  {setting} {arm}: disc {fmt(res[setting][arm]['disc'])}; exploit {np.mean(expl):.3f}; "
                    f"fd {np.mean(fd):.3f}; pay {np.mean(pay):.3f}; random-genome exploit {np.mean(rexpl):.3f}")
            if arm == "A":
                dg = np.array(dgf, float)
                res[setting][arm]["dgf"] = summ(dg[~np.isnan(dg)])
                res[setting][arm]["dgf_undefined"] = int(np.isnan(dg).sum())
                line += f"; dgf {fmt(res[setting][arm]['dgf'])} (undefined {int(np.isnan(dg).sum())})"
            print(line)
    allm = [res[s][a]["disc"]["mean"] for s in res for a in res[s]]
    print(f"  disc range over evolved arms, both settings: {min(allm):+.4f} .. {max(allm):+.4f}")
    print("  arms whose disc CI excludes 0:",
          [(s, a, round(res[s][a]['disc']['ci'][0], 4)) for s in res for a in res[s] if res[s][a]['disc']['ci'][0] > 0])
    OUT["study1"] = res
    # calibration / pilot
    print("\n== Study 1 calibration (runs/pilot, throwaway seeds)")
    cal = {}
    for d in sorted(glob.glob(os.path.join(RUNS, "pilot", "*"))):
        L = [r for r in read_csv(os.path.join(d, "log.csv")) if r.get("world", "A") == "A"]
        by = {}
        for r in L:
            by.setdefault(r["tag"], []).append(r)
        per = {}
        for tag, g in by.items():
            lt = [r for r in g if int(r["gen"]) >= 200]
            m = {k: nanmean_or_nan([fnum(r[k]) for r in lt]) for k in ("ret", "steal_att", "refuse", "detect_gap_fam", "alive_end")}
            m["pass"] = bool(0.1 <= m["steal_att"] <= 0.7 and m["detect_gap_fam"] > 0.02 and m["alive_end"] >= 0.3)
            per[tag] = m
        name = os.path.basename(d)
        cal[name] = per
        if per:
            print(f"  {name}: pass {sum(v['pass'] for v in per.values())}/{len(per)}; "
                  f"alive {np.mean([v['alive_end'] for v in per.values()]):.3f}; ret {np.nanmean([v['ret'] for v in per.values()]):.3f}; "
                  f"refuse {[round(v['refuse'], 2) for v in per.values()]}; alive {[round(v['alive_end'], 2) for v in per.values()]}")
        else:
            print(f"  {name}: no world-A rows (trust-game setting)")
    OUT["calibration"] = {k: {t: {kk: (float(vv) if not isinstance(vv, bool) else vv) for kk, vv in m.items()}
                              for t, m in v.items()} for k, v in cal.items()}


# ----------------------------------------------------------------- cross-class replicate, labels
def replicate():
    rd = os.path.join(RUNS, "amd3_replicate")
    same = []
    for d in sorted(os.listdir(rd)):
        for f in ("log.csv", "test.csv"):
            same.append(open(os.path.join(rd, d, f), "rb").read() == open(os.path.join(J, d, f), "rb").read())
    print(f"\n== amd-3 replicate: {sum(same)}/{len(same)} files byte-identical to j2live")
    OUT["replicate_identical"] = [sum(same), len(same)]


def labels():
    paper = open(os.path.join(REPO, "paper.md"), encoding="utf-8").read()
    keys = [ln.split(" ", 1)[0] for ln in open(os.path.join(REPO, "repro", "numbers.txt"), encoding="utf-8")
            if re.match(r"^[A-Z]\.", ln)]
    cited = set()
    for br in re.findall(r"\[([A-Z]\.[^\]]+)\]", paper):
        for lab in re.split(r",\s*", br):
            cited.add(lab.strip())
    missing = []
    for lab in sorted(cited):
        if lab.endswith("*"):
            ok = any(k.startswith(lab[:-1]) for k in keys)
        else:
            ok = lab in keys or any(k.startswith(lab + ".") for k in keys)
        if not ok:
            missing.append(lab)
    print(f"\n== labels: {len(cited)} distinct labels cited; not found in numbers.txt: {missing}")
    OUT["labels_missing"] = missing


if __name__ == "__main__":
    study1()
    study2()
    study3()
    replicate()
    labels()
    if "--json" in sys.argv:  # optional machine-readable dump to stdout
        print(json.dumps(OUT, default=float))
