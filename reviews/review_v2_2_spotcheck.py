"""Independent spot checks of version 2 numbers from shipped logs (no scorer imported, no simulator).
Usage: python spotcheck.py <repo>"""
import csv, glob, json, os, sys, hashlib
import numpy as np

R = sys.argv[1]
J = os.path.join(R, "repro", "runs", "j2live")
NUM = {l.split(" ", 1)[0]: json.loads(l.split(" ", 1)[1]) for l in open(os.path.join(R, "repro", "numbers.txt"), encoding="utf8") if l.strip()}


def rows(pattern):
    out = {}
    for d in sorted(glob.glob(os.path.join(J, pattern))):
        for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
            out.setdefault(r["tag"], []).append(r)
    return out


def f(x):
    try:
        return float(x)
    except ValueError:
        return float("nan")


def show(name, mine, label):
    v = NUM[label]
    v = v["mean"] if isinstance(v, dict) and "mean" in v else v
    print(f"{name:42s} mine {mine: .5f}   {label} {v if not isinstance(v, float) else round(v, 5)}")


# 1-3. batch 14 GC cells with registered exclusion, and P-1 mean
gr, trig = {}, {}
for arm in ("own", "inert"):
    for s in ("k1", "k2", "k3"):
        for t, rs in rows(f"e4k_GC{arm}_b14{s}_GC?").items():
            gr[(arm, t, s)] = np.mean([f(r["gr_mean"]) for r in rs if 80 <= int(r["gen"]) <= 99])
            if arm == "own":
                trig[(t, s)] = np.mean([f(r["trig_frac"]) for r in rs])
kept = [u for u in trig if trig[u] >= 0.001]
pops = sorted({t for t, _ in kept})
pp = {a: {t: np.mean([gr[(a, t, s)] for (tt, s) in kept if tt == t]) for t in pops} for a in ("own", "inert")}
show("b14 GCown cell (kept)", np.mean(list(pp["own"].values())), "AA.cells.GCown")
show("b14 GCinert cell (kept)", np.mean(list(pp["inert"].values())), "AA.cells.GCinert")
show("b14 P-1 mean", np.mean([pp["own"][t] - pp["inert"][t] for t in pops]), "AA.contrasts.P-1")
print("   b14 excluded units:", len(trig) - len(kept), " all-unit GC inert late:", round(np.mean([gr[k] for k in gr if k[0] == "inert"]), 4),
      " all-unit GC own late:", round(np.mean([gr[k] for k in gr if k[0] == "own"]), 4))

# 4. batch 12 RG cells (gr_late gens 80-99)
for arm, lab in (("g", "Y.cells.RGg"), ("inert", "Y.cells.RGinert")):
    rr = rows(f"e4i_RG{arm}_b12RG?") or rows(f"e4i_RG{arm}_*")
    show(f"b12 RG{arm} cell", np.mean([np.mean([f(r["gr_mean"]) for r in rs if 80 <= int(r["gen"]) <= 99]) for rs in rr.values()]), lab)

# 5-8. batch 17 cells: ret, steal_att, alive_end over gens 200-299
def b17cell(arm, col):
    vals = []
    for d in sorted(glob.glob(os.path.join(J, f"e4m_{arm}_b17s?"))):
        for t, rs in {}.items():
            pass
        L = {}
        for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
            L.setdefault(r["tag"], []).append(r)
        for t, rs in L.items():
            g = max(int(r["gen"]) for r in rs)
            w = [f(r[col]) for r in rs if int(r["gen"]) >= 2 * (g + 1) // 3]
            w = [x for x in w if x == x]
            if w:
                vals.append(np.mean(w))
    return np.mean(vals)

show("b17 ret P", b17cell("P", "ret"), "AB.cells.ret.P")
show("b17 steal_att Pcost", b17cell("Pcost", "steal_att"), "AB.cells.steal.Pcost")
show("b17 steal_att Pcap", b17cell("Pcap", "steal_att"), "AB.cells.steal.Pcap")
show("b17 alive_end Pns", b17cell("Pns", "alive_end"), "AB.cells.alive.Pns")
show("b17 alive_end PIns", b17cell("PIns", "alive_end"), "AB.cells.alive.PIns")

# 9-12. batch 18: early/late para_gap of Bon, P-1 (rise Bon - Bfrz), per population mean over u1,u2
U = {}
for arm in ("Bon", "Bfrz"):
    for s in ("u1", "u2"):
        for t, rs in rows(f"e4n_{arm}_b18{s}_?").items():
            e = np.nanmean([f(r["para_gap"]) for r in rs if int(r["gen"]) <= 9])
            l = np.nanmean([f(r["para_gap"]) for r in rs if 90 <= int(r["gen"]) <= 99])
            U[(arm, t, s)] = (e, l)
tags = sorted({t for _, t, _ in U})
P = lambda a, i: np.array([np.mean([U[(a, t, s)][i] for s in ("u1", "u2")]) for t in tags])
show("b18 early Bon", P("Bon", 0).mean(), "AD.cells.early.Bon")
show("b18 late Bon", P("Bon", 1).mean(), "AD.cells.late.Bon")
rise_on, rise_frz = P("Bon", 1) - P("Bon", 0), P("Bfrz", 1) - P("Bfrz", 0)
show("b18 P-1 rise Bon - Bfrz", (rise_on - rise_frz).mean(), "AD.contrasts.P-1")
show("b18 median rise Bon", float(np.median(rise_on)), "AG.b18.rise_Bon_median")
srt = np.sort(rise_on)[::-1]
show("b18 top-5 share", srt[:5].sum() / rise_on.sum(), "AG.b18.rise_Bon_top5_share")
print("   b18 populations:", len(tags), tags[0], "..", tags[-1], " early<0.01:", int((P("Bon", 0) < 0.01).sum()))

# 13. b13 trigger rates of the two failing units
for t in ("_b4g15", "_b4g41"):
    rs = [r for d in glob.glob(os.path.join(J, "e4j_GCg_b13r1_GC?")) for r in csv.DictReader(open(os.path.join(d, "log.csv"))) if r["tag"] == t]
    print(f"b13 trig {t}: mine {np.mean([f(r['trig_frac']) for r in rs]):.6f}  AG.b13.fail_trig {NUM['AG.b13.fail_trig'][t]}")

# 14. AF: batch 12x byte identity (msi vs PIT originals), per merged file
same = tot = 0
for d in sorted(glob.glob(os.path.join(J, "e4i_GC*_b12GC?_msi"))):
    o = d[:-4]
    for fn in ("log.csv", "test.csv", "test_summary.csv"):
        a, b = os.path.join(d, fn), os.path.join(o, fn)
        if os.path.isfile(a) and os.path.isfile(b):
            tot += 1
            same += open(a, "rb").read() == open(b, "rb").read()
print(f"b12x identical files: {same}/{tot}   AF.files_identical {NUM['AF.files_identical']}")

# 15. b11 GC s0.5 effect from shipped invasion.json
inv = json.load(open(os.path.join(R, "repro", "runs", "b11", "b11_GC_s0.5", "invasion.json")))
show("b11 GC s0.5 (invasion.json)", inv["summary"]["effect"]["mean"], "W.b11_GC_s0.5")
