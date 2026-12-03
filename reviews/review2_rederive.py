"""Independent re-derivation for red-team review 2 of paper 7 (draft 5).

Reads ONLY the shipped CSV/JSON/NPZ files under ./repo/repro/runs and the shipped hash files under ./repo/prereg.
Imports none of the authors' scorers or simulators; runs no simulation. numpy + csv only.
The genome probe re-implements the 6-4-6 policy forward pass from the documented genome layout.

    python rederive.py [path/to/repo]

Prints one line per check. Bootstrap: own implementation, B = 10000, seed 777 (deliberately NOT the authors' 12345),
plus a t-interval; the authors' seed is also reproduced with a fresh generator per contrast for comparison
(their scorers share one generator across contrasts, so their CIs differ from any fresh-seed CI by MC error).
"""
import csv
import hashlib
import json
import math
import os
import sys

import numpy as np

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "repo")
RUNS = os.path.join(REPO, "repro", "runs")
J = os.path.join(RUNS, "j2live")
B = 10000
NUM = {}
for line in open(os.path.join(REPO, "repro", "numbers.txt"), encoding="utf-8"):
    k, _, v = line.strip().partition(" ")
    try:
        NUM[k] = json.loads(v)
    except Exception:
        NUM[k] = v


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def nanmean_or_nan(x):
    x = np.asarray(x, float)
    return math.nan if np.all(np.isnan(x)) else float(np.nanmean(x))


_cache = {}


def late(d, cols, lo=200, hi=299):
    """{tag: {col: mean over defined window rows, nan if none}} for one run directory."""
    key = (d, tuple(cols), lo, hi)
    if key in _cache:
        return _cache[key]
    rows = {}
    with open(os.path.join(J, d, "log.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            rows.setdefault(r["tag"], []).append(r)
    out = {}
    for t, rs in rows.items():
        gmax = max(int(r["gen"]) for r in rs)
        assert gmax == 299, (d, t, gmax)
        w = [r for r in rs if lo <= int(r["gen"]) <= hi]
        assert len(w) == hi - lo + 1
        out[t] = {c: nanmean_or_nan([f(r[c]) for r in w]) for c in cols}
    _cache[key] = out
    return out


def disc(d):
    T = {}
    with open(os.path.join(J, d, "test.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            T.setdefault(r["tag"], []).append(r)
    out = {}
    for t, rs in T.items():
        g = max(int(r["gen"]) for r in rs)
        per = {r["type"]: f(r["send"]) for r in rs if r["pop"] == "evolved" and r["cond"] == "normal" and int(r["gen"]) == g}
        out[t] = per["honest"] - (per["fake"] + per["alld"]) / 2
    return out


def arm(prefix, a, blk, nblk, cols):
    D = {}
    for b in range(nblk):
        D.update(late(f"{prefix}_{a}_{blk}{b}", cols))
    return D


def arm_disc(prefix, a, blk, nblk):
    D = {}
    for b in range(nblk):
        D.update(disc(f"{prefix}_{a}_{blk}{b}"))
    return D


def bootci(x, seed=777):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def tci(x):
    x = np.asarray(x, float)
    n = len(x)
    tcrit = {29: 2.045, 99: 1.984}.get(n - 1, 1.96 + 2.4 / max(n - 1, 1))  # adequate for n >= 30
    se = x.std(ddof=1) / math.sqrt(n)
    return [float(x.mean() - tcrit * se), float(x.mean() + tcrit * se)]


def pdiff(D1, D2, k, fill=None):
    ts = sorted(set(D1) & set(D2))
    x = []
    for t in ts:
        u, v = D1[t][k] if isinstance(D1[t], dict) else D1[t], D2[t][k] if isinstance(D2[t], dict) else D2[t]
        if fill is not None:
            u = fill if math.isnan(u) else u
            v = fill if math.isnan(v) else v
        if not (math.isnan(u) or math.isnan(v)):
            x.append(u - v)
    return np.array(x)


def single(D, k):
    return np.array([v[k] for v in D.values() if not math.isnan(v[k])])


def show(label, x, paper_key=None, extra=""):
    m = float(np.mean(x))
    ci, ci12, ti = bootci(x), bootci(x, 12345), tci(x)
    s = (f"{label:<38} mean {m:+.4f}  boot777 [{ci[0]:+.4f}, {ci[1]:+.4f}]  boot12345 [{ci12[0]:+.5f}, {ci12[1]:+.4f}]"
         f"  t [{ti[0]:+.4f}, {ti[1]:+.4f}]  n {len(x)} pos {int((x > 0).sum())}")
    if paper_key:
        v = NUM.get(paper_key)
        if isinstance(v, dict) and "mean" in v:
            ok = abs(v["mean"] - m) < 1e-9 and v.get("n", len(x)) == len(x) and v.get("pos", int((x > 0).sum())) == int((x > 0).sum())
            s += (f"\n{'':38} numbers.txt {paper_key}: {v['mean']:+.4f} [{v['ci'][0]:+.5f}, {v['ci'][1]:+.4f}] n {v.get('n')}"
                  f" pos {v.get('pos')}  -> {'MATCH (mean/n/pos)' if ok else 'MISMATCH'}")
        else:
            s += f"\n{'':38} numbers.txt {paper_key}: {v}"
    print(s + extra)
    return m, ci


def cellmean(D, k):
    x = single(D, k)
    return float(x.mean()), len(x)


def chk_cell(label, D, k, key):
    m, n = cellmean(D, k)
    v = NUM.get(key)
    pm = v["mean"] if isinstance(v, dict) else v
    print(f"  cell {label:<26} {m:.4f} (n {n})   numbers.txt {key} = {pm:.4f}  {'MATCH' if abs(pm - m) < 1e-9 else 'MISMATCH'}")


def undef(Ds, k):
    return sorted(f"{a}{t}" for a, D in Ds.items() for t, v in D.items() if math.isnan(v[k]))


print("=" * 30, "repo:", REPO)

# ------------------------------------------------------------------ hashes of the new preregistrations
print("\n## Hashes (shipped file sha256 vs registered)")
loc = {"designs/b7_fixed_shuffle.md": "prereg/b7_fixed_shuffle.md", "designs/b9_random_partner_gossip.md": "prereg/b9_random_partner_gossip.md",
       "designs/b3a_st7_addendum.md": "prereg/b3a_st7_addendum.md", "b7_score.py": "repro/b7_score.py", "b9_score.py": "repro/b9_score.py",
       "b3a_score.py": "repro/b3a_score.py", "readout_guard.py": "repro/readout_guard.py", "e4h_sim.py": "repro/sim/e4h_sim.py",
       "test_e4h.py": "repro/sim/test_e4h.py", "e3c_sim.py": "repro/sim/e3c_sim.py", "e4g_sim.py": "repro/sim/e4g_sim.py",
       "test_e4g.py": "repro/sim/test_e4g.py", "b4_score.py": "repro/b4_score.py", "b3_score.py": "repro/b3_score.py",
       "runs/b7_queue.json": "repro/runs/b7_queue.json", "runs/b9_queue.json": "repro/runs/b9_queue.json",
       "runs/b3a_queue.json": "repro/runs/b3a_queue.json", "designs/b4_gossip.md": "prereg/b4_gossip.md",
       "designs/b3_stakeholder.md": "prereg/b3_stakeholder.md"}
for hf in ("b7_fixed_shuffle.sha256", "b9_random_partner_gossip.sha256", "b3a_st7_addendum.sha256", "b4_gossip.sha256",
           "b3_stakeholder.sha256"):
    for line in open(os.path.join(REPO, "prereg", hf), encoding="utf-8"):
        p = line.split()
        if len(p) != 2 or line.startswith("#"):
            continue
        name = p[1].lstrip("*")
        path = loc.get(name)
        if path is None or not os.path.exists(os.path.join(REPO, path)):
            print(f"  {hf:<34} {name:<38} NOT SHIPPED / unmapped")
            continue
        h = hashlib.sha256(open(os.path.join(REPO, path), "rb").read()).hexdigest()
        print(f"  {hf:<34} {name:<38} {'OK' if h == p[0] else 'DIFFERS (' + h[:12] + ')'}")

# ------------------------------------------------------------------ configs of the new batches
print("\n## Run configs (new batches)")
EXP = {("e4h", "GC"): dict(PERSIST=True, NODEATH=False, INV_FREE=False, GOSSIP_K=8, GOSSIP_SD=0.0, GOSSIP_MODE=0),
       ("e4h", "GCfix"): dict(PERSIST=True, NODEATH=False, INV_FREE=False, GOSSIP_K=8, GOSSIP_SD=0.0, GOSSIP_MODE=3),
       ("e4h", "GN"): dict(PERSIST=True, NODEATH=False, INV_FREE=False, GOSSIP_MODE=1),
       ("e4h", "RG"): dict(PERSIST=False, NODEATH=True, INV_FREE=True, GOSSIP_K=8, GOSSIP_SD=0.0, GOSSIP_MODE=0),
       ("e4h", "RGfix"): dict(PERSIST=False, NODEATH=True, INV_FREE=True, GOSSIP_K=8, GOSSIP_SD=0.0, GOSSIP_MODE=3),
       ("e4h", "RN"): dict(PERSIST=False, NODEATH=True, INV_FREE=True, GOSSIP_MODE=1),
       ("e3c", "PC"): dict(PERSIST=True, NODEATH=True, INV_FREE=True), ("e3c", "RC"): dict(PERSIST=False, NODEATH=True, INV_FREE=True),
       ("e3d", "P"): dict(PERSIST=True, NODEATH=False, INV_FREE=False), ("e3d", "PC"): dict(PERSIST=True, NODEATH=True, INV_FREE=True),
       ("e3d", "PN"): dict(PERSIST=True, NODEATH=True, INV_FREE=False), ("e3d", "PI"): dict(PERSIST=True, NODEATH=False, INV_FREE=True)}
bad, crc = [], {}
for d in sorted(os.listdir(J)):
    pre, a, blk = d.split("_")
    if not (blk.startswith("b7g") or blk.startswith("b9g") or blk.startswith("b3a") or pre == "e3d"):
        continue
    c = json.load(open(os.path.join(J, d, "config.json")))
    for k, v in EXP[(pre, a)].items():
        if c["consts"].get(k) != v:
            bad.append((d, k, c["consts"].get(k), v))
    crc.setdefault((pre, blk[:3]), set()).add(c.get("code_crc32"))
    if c["gens"] != 300:
        bad.append((d, "gens", c["gens"]))
print("  config mismatches:", bad or "none")
print("  code_crc32 per (sim, batch):", {f"{k[0]}/{k[1]}": sorted(v) for k, v in crc.items()})
b3crc = {json.load(open(os.path.join(J, f"e3c_{a}_b3s0", "config.json"))).get("code_crc32") for a in ("P", "PC", "RC")}
print("  code_crc32 of batch 3 e3c runs:", sorted(b3crc))

# ------------------------------------------------------------------ Study 2 (batch 3)
print("\n## Study 2 (batch 3, tags _b3s00.._b3s29)")
C3 = ["ret", "detect_gap_fam", "steal_att", "refuse", "alive_end"]
S2 = {a: arm("e3c", a, "b3s", 3, C3) for a in ("P", "PC", "PN", "PI", "RC", "PCshuf")}
S2d = {a: arm_disc("e3c", a, "b3s", 3) for a in ("P", "PC")}
show("ST-1 ret P-PC", pdiff(S2["P"], S2["PC"], "ret"), "F.P_minus_PC_ret")
show("ST-2 ret P-PN", pdiff(S2["P"], S2["PN"], "ret"), "F.P_minus_PN_ret")
show("ST-3 ret P-PI", pdiff(S2["P"], S2["PI"], "ret"), "F.P_minus_PI_ret")
show("ST-4 dgf PC", single(S2["PC"], "detect_gap_fam"), "F.PC_dgf")
show("ST-5 disc PC-P", pdiff(S2d["PC"], S2d["P"], None), "F.PC_minus_P_disc")
show("ST-6 ret PC-PCshuf", pdiff(S2["PC"], S2["PCshuf"], "ret"), "F.PC_minus_PCshuf_ret")
x7 = pdiff(S2["PC"], S2["RC"], "ret")
show("ST-7 ret PC-RC", x7, "F.PC_minus_RC_ret")
los = [bootci(x7, s)[0] for s in range(1, 201)]
print(f"  ST-7 lower bound over own seeds 1..200: >0 in {np.mean(np.array(los) > 0):.2f}, range [{min(los):+.5f}, {max(los):+.5f}]")
print("  undefined ret:", undef(S2, "ret"), " numbers.txt F.undefined:", NUM.get("F.undefined.ret", NUM.get("F.undefined")))
for a, k, key in (("P", "ret", "F.cells.ret.P"), ("PC", "ret", "F.cells.ret.PC"), ("PN", "ret", "F.cells.ret.PN"),
                  ("PN", "refuse", "F.cells.refuse.PN"), ("P", "steal_att", "F.cells.steal.P"), ("PC", "steal_att", "F.cells.steal.PC"),
                  ("PI", "steal_att", "F.cells.steal.PI"), ("P", "alive_end", "F.cells.alive.P"), ("PI", "alive_end", "F.cells.alive.PI")):
    chk_cell(f"{k} {a}", S2[a], k, key)
show("V ST-2 P-PN, undefined as 0", pdiff(S2["P"], S2["PN"], "ret", fill=0.0), "V.ST2_P_minus_PN_undef_as_0")

# ------------------------------------------------------------------ ST-7 addendum (batch 3a)
print("\n## ST-7 addendum (batch 3a, _b3a00.._b3a99)")
SA = {a: arm("e3c", a, "b3a", 10, ["ret"]) for a in ("PC", "RC")}
xa = pdiff(SA["PC"], SA["RC"], "ret")
m, ci = show("A-ST-7 ret PC-RC (100 new)", xa, "S.new")
ci12 = bootci(xa, 12345)
print(f"  rule: POS if lower>0; NEG if upper<0.02 -> {'POSITIVE' if m > 0 and ci12[0] > 0 else ('NEGATIVE' if ci12[1] < 0.02 else 'UNRESOLVED')}"
      f"   numbers.txt S.A_ST_7 = {NUM.get('S.A_ST_7')}; undefined: {undef(SA, 'ret')}")
show("pooled 130 seeds PC-RC (post hoc)", np.concatenate([x7, xa]))
print(f"  cells PC {cellmean(SA['PC'], 'ret')[0]:.4f}  RC {cellmean(SA['RC'], 'ret')[0]:.4f}")

# ------------------------------------------------------------------ manipulation check (batch 8, e3d)
print("\n## Manipulation check (batch 8, e3d re-runs of _b3s00.._b3s09)")
for a in ("P", "PC", "PN", "PI"):
    dd = list(csv.reader(open(os.path.join(J, f"e3d_{a}_b3s0", "log.csv"), newline="")))
    cc = list(csv.reader(open(os.path.join(J, f"e3c_{a}_b3s0", "log.csv"), newline="")))
    same_log = len(dd) == len(cc) and all(r[:len(cc[0])] == q for r, q in zip(dd, cc))
    same_test = open(os.path.join(J, f"e3d_{a}_b3s0", "test.csv"), "rb").read() == open(os.path.join(J, f"e3c_{a}_b3s0", "test.csv"), "rb").read()
    same_sum = open(os.path.join(J, f"e3d_{a}_b3s0", "test_summary.csv"), "rb").read() == open(os.path.join(J, f"e3c_{a}_b3s0", "test_summary.csv"), "rb").read()
    L = late(f"e3d_{a}_b3s0", ["fb_gap", "fb_ok_low", "fb_ok_high"])
    g = [v["fb_gap"] for v in L.values() if not math.isnan(v["fb_gap"])]
    lo_ = [v["fb_ok_low"] for v in L.values() if not math.isnan(v["fb_ok_low"])]
    hi_ = [v["fb_ok_high"] for v in L.values() if not math.isnan(v["fb_ok_high"])]
    print(f"  {a:<3} log identical {same_log}, test identical {same_test}, summary identical {same_sum}; fb_gap {np.mean(g):.4f} (n {len(g)}, "
          f"range {min(g):+.3f}..{max(g):+.3f}; median {np.median(g):+.3f}); ok_low {np.mean(lo_):.3f} ok_high {np.mean(hi_):.3f}"
          f"   numbers.txt M.{a}.fb_gap = {NUM.get(f'M.{a}.fb_gap'):.4f}")

# ------------------------------------------------------------------ Study 3 (batch 4)
print("\n## Study 3 (batch 4, _b4g00.._b4g59)")
C4 = ["rep_gap", "ret", "detect_gap_fam", "refuse", "steal_att", "badrep_frac", "alive_end"]
A4 = ["G0", "GN", "GC", "GCshuf", "GCC", "GNC"]
S3 = {a: arm("e4g", a, "b4g", 6, C4) for a in A4}
S3d = {a: arm_disc("e4g", a, "b4g", 6) for a in ("GC", "GN")}
for lab, a1, a2, k in (("G-1", "GC", "GCshuf", "rep_gap"), ("G-2", "GC", "GN", "rep_gap"), ("G-3", "G0", "GN", "rep_gap"),
                       ("G-4", "GC", "G0", "rep_gap"), ("G-6", "GC", "GCC", "ret"), ("G-7", "GCC", "GNC", "ret"), ("G-8", "GN", "GCC", "ret")):
    show(f"{lab} {k} {a1}-{a2}", pdiff(S3[a1], S3[a2], k), f"G.contrasts.{lab}")
show("G-5 dgf GC", single(S3["GC"], "detect_gap_fam"), "G.contrasts.G-5")
show("G-9 disc GC-GN", pdiff(S3d["GC"], S3d["GN"], None), "G.contrasts.G-9")
print("  undefined rep:", len(undef(S3, "rep_gap")), " ret:", len(undef(S3, "ret")), undef(S3, "ret"))
for a in A4:
    chk_cell(f"rep {a}", S3[a], "rep_gap", f"G.cells.rep.{a}")
for a in ("GC", "GCC"):
    chk_cell(f"ret {a}", S3[a], "ret", f"G.cells.ret.{a}")
for a in ("GC", "GCshuf", "GCC"):
    chk_cell(f"refuse {a}", S3[a], "refuse", f"G.cells.refuse.{a}")
for a in ("GCC", "GNC"):
    chk_cell(f"steal_att {a}", S3[a], "steal_att", f"G.cells.steal_att.{a}")
print("  post hoc (V.*):")
for lab, a1, a2, k, key in (("GC-GN ret", "GC", "GN", "ret", "V.GC_minus_GN_ret"), ("GC-GCshuf ret", "GC", "GCshuf", "ret", "V.GC_minus_GCshuf_ret"),
                            ("G0-GN refuse", "G0", "GN", "refuse", "V.G0_minus_GN_refuse"), ("GC-GN refuse", "GC", "GN", "refuse", "V.GC_minus_GN_refuse"),
                            ("G0-GN steal", "G0", "GN", "steal_att", "V.G0_minus_GN_steal"), ("GC-GN steal", "GC", "GN", "steal_att", "V.GC_minus_GN_steal"),
                            ("GCC-GC rep", "GCC", "GC", "rep_gap", "V.GCC_minus_GC_rep")):
    show("V " + lab, pdiff(S3[a1], S3[a2], k), key)
show("V G-6 undef as 0", pdiff(S3["GC"], S3["GCC"], "ret", fill=0.0), "V.G6_undef_as_0")
show("V G-8 undef as 0", pdiff(S3["GN"], S3["GCC"], "ret", fill=0.0), "V.G8_undef_as_0")
# extra diagnostics for the review
g6 = pdiff(S3["GC"], S3["GCC"], "ret"); gcgn = pdiff(S3["GC"], S3["GN"], "ret")
print(f"  ratio of GC-GN ret CI upper to G-6 mean: {bootci(gcgn)[1] / g6.mean():.2f}")
allrep = np.array([v["rep_gap"] for a in A4 for v in S3[a].values() if not math.isnan(v["rep_gap"])])
allref = np.array([v["refuse"] for a in A4 for v in S3[a].values() if not math.isnan(v["rep_gap"])])
print(f"  corr(rep_gap, refuse) over runs: {np.corrcoef(allrep, allref)[0, 1]:+.3f}")
x1 = pdiff(S3["GC"], S3["GCshuf"], "rep_gap")
print(f"  G-1 per-seed SD {x1.std(ddof=1):.4f}; 80%-power MDE (2.8 SE) {2.8 * x1.std(ddof=1) / math.sqrt(len(x1)):.4f}")

# ------------------------------------------------------------------ Study 3b (batch 7)
print("\n## Study 3b (batch 7, _b7g00.._b7g59)")
S7 = {a: arm("e4h", a, "b7g", 6, C4) for a in ("GC", "GCfix", "GN")}
show("F-1 rep GC-GCfix", pdiff(S7["GC"], S7["GCfix"], "rep_gap"), "K.contrasts.F-1")
show("F-2 ret GC-GCfix", pdiff(S7["GC"], S7["GCfix"], "ret"), "K.contrasts.F-2")
show("F-3 rep GC-GN", pdiff(S7["GC"], S7["GN"], "rep_gap"), "K.contrasts.F-3")
show("X refuse GCfix-GC", pdiff(S7["GCfix"], S7["GC"], "refuse"), "K.contrasts.X-refuse")
show("X steal GCfix-GC", pdiff(S7["GCfix"], S7["GC"], "steal_att"), "K.contrasts.X-steal")
show("V b7 GC-GN steal", pdiff(S7["GC"], S7["GN"], "steal_att"), "V.b7_GC_minus_GN_steal")
show("V b7 GC-GN refuse", pdiff(S7["GC"], S7["GN"], "refuse"), "V.b7_GC_minus_GN_refuse")
show("V b7 GC-GN ret", pdiff(S7["GC"], S7["GN"], "ret"), "V.b7_GC_minus_GN_ret")
print("  undefined ret:", undef(S7, "ret"), " vs K.undefined.ret", NUM.get("K.undefined.ret"))
for a in ("GC", "GCfix", "GN"):
    print(f"  cells {a}: rep {cellmean(S7[a], 'rep_gap')[0]:.4f} ret {cellmean(S7[a], 'ret')[0]:.4f} refuse {cellmean(S7[a], 'refuse')[0]:.4f}"
          f" steal {cellmean(S7[a], 'steal_att')[0]:.4f} badrep_frac {cellmean(S7[a], 'badrep_frac')[0]:.4f}")
# pooled replication of 'GC - GN rep' (G-2 + F-3), post hoc
show("pooled G-2+F-3 rep GC-GN (post hoc)", np.concatenate([pdiff(S3["GC"], S3["GN"], "rep_gap"), pdiff(S7["GC"], S7["GN"], "rep_gap")]))

# ------------------------------------------------------------------ Study 3c (batch 9)
print("\n## Study 3c (batch 9, _b9g00.._b9g99)")
S9 = {a: arm("e4h", a, "b9g", 10, C4) for a in ("RG", "RGfix", "RN")}
show("R-1 rep RG-RGfix", pdiff(S9["RG"], S9["RGfix"], "rep_gap"), "N.contrasts.R-1")
show("R-2 rep RG-RN", pdiff(S9["RG"], S9["RN"], "rep_gap"), "N.contrasts.R-2")
show("X refuse RG-RGfix", pdiff(S9["RG"], S9["RGfix"], "refuse"), "N.contrasts.X-refuse")
show("X steal RG-RGfix", pdiff(S9["RG"], S9["RGfix"], "steal_att"), "N.contrasts.X-steal")
show("X ret RG-RN", pdiff(S9["RG"], S9["RN"], "ret"), "N.contrasts.X-ret")
show("post hoc ret RG-RGfix", pdiff(S9["RG"], S9["RGfix"], "ret"))
print("  undefined rep/ret:", undef(S9, "rep_gap"), undef(S9, "ret"))
for a in ("RG", "RGfix", "RN"):
    print(f"  cells {a}: rep {cellmean(S9[a], 'rep_gap')[0]:+.4f} refuse {cellmean(S9[a], 'refuse')[0]:.4f} steal {cellmean(S9[a], 'steal_att')[0]:.4f}"
          f" badrep_frac {cellmean(S9[a], 'badrep_frac')[0]:.4f} ret {cellmean(S9[a], 'ret')[0]:.4f}")
x9 = pdiff(S9["RG"], S9["RGfix"], "rep_gap")
print(f"  R-1 per-seed SD {x9.std(ddof=1):.4f}; 80%-power MDE {2.8 * x9.std(ddof=1) / math.sqrt(len(x9)):.4f}")

# ------------------------------------------------------------------ byte identity (R, T)
print("\n## Byte identity")
for sub, pre in (("amd3_replicate", ""), ("intel1_replicate", "e4g"), ("intel1_replicate", "e4h")):
    rd = os.path.join(RUNS, sub)
    same = tot = 0
    dirs = [d for d in sorted(os.listdir(rd)) if d.startswith(pre)]
    for d in dirs:
        for fn in ("log.csv", "test.csv"):
            tot += 1
            same += hashlib.sha256(open(os.path.join(rd, d, fn), "rb").read()).digest() == \
                hashlib.sha256(open(os.path.join(J, d, fn), "rb").read()).digest()
    cfgdiff = sum(json.load(open(os.path.join(rd, d, "config.json")))["set"] != json.load(open(os.path.join(J, d, "config.json")))["set"] for d in dirs)
    print(f"  {sub}/{pre or '*'}: {len(dirs)} dirs, {same}/{tot} log+test files byte-identical; config 'set' differs in {cfgdiff} dirs")
print("  numbers.txt:", NUM.get("R.amd3_files_identical"), NUM.get("T.study3_files_identical"), NUM.get("T.study3b_files_identical"))

# ------------------------------------------------------------------ genome probe (own forward pass)
print("\n## Genome probe (own re-implementation of the 6-4-6 tanh/sigmoid policy)")
Z = np.load(os.path.join(RUNS, "e4g_final_genomes.npz"))
NF, H, NO, REF = 6, 4, 6, 5


def pol(G, X):
    o = 0
    W1 = G[:, o:o + NF * H].reshape(-1, NF, H); o += NF * H
    b1 = G[:, o:o + H]; o += H
    W2 = G[:, o:o + H * NO].reshape(-1, H, NO); o += H * NO
    b2 = G[:, o:o + NO]
    h = np.tanh(np.einsum("rk,rkh->rh", X, W1) + b1)
    return 1 / (1 + np.exp(-(np.einsum("rh,rho->ro", h, W2) + b2)))


for a in A4:
    per, slope = [], []
    for k in sorted(x for x in Z.files if x.startswith(a + "_")):
        G = Z[k].astype(float)
        base = np.tile([0.5, 0.0, 1.0, 1.0, 0.0, 0.0], (len(G), 1))
        lo, hi = base.copy(), base.copy(); lo[:, 4], hi[:, 4] = -0.5, 0.5
        per.append(float((pol(G, lo)[:, REF] - pol(G, hi)[:, REF]).mean()))
        # robustness: a stranger (no records) and a full-range contrast rep -1 vs +1
        s0 = np.tile([0.0, 0.0, 0.0, 1.0, 0.0, 0.0], (len(G), 1)); l2, h2 = s0.copy(), s0.copy(); l2[:, 4], h2[:, 4] = -1, 1
        slope.append(float((pol(G, l2)[:, REF] - pol(G, h2)[:, REF]).mean()))
    per, slope = np.array(per), np.array(slope)
    v = NUM.get(f"V.probe_refuse_badrep_minus_goodrep.{a}")
    print(f"  {a:<7} probe {per.mean():+.4f} {bootci(per)}  (numbers.txt {v['mean']:+.4f})  stranger rep -1 vs +1: {slope.mean():+.4f} {bootci(slope)}")

# ------------------------------------------------------------------ positive control: can only be checked for internal consistency
print("\n## Positive control (Q.*): not re-runnable under the review rules (runs the simulator); internal checks only")
for s in ("0.0", "0.05", "0.2", "0.5"):
    v = NUM.get(f"Q.s{s}.clean_minus_shuf"); c, h = NUM.get(f"Q.s{s}.rep_clean"), NUM.get(f"Q.s{s}.rep_shuf")
    print(f"  s {s}: clean {c:.4f} shuf {h:.4f} diff {v['mean']:+.4f} n {v['n']} (paper says 'all 60 seeds')")

# ------------------------------------------------------------------ V. calibration and early sharing
print("\n## V.cal_means, V.b3_ret_gen0_9")
for d in ("calA_p0", "calA_p1"):
    rows = {}
    for r in csv.DictReader(open(os.path.join(RUNS, "pilot", d, "log.csv"), newline="")):
        rows.setdefault(r["tag"], []).append(r)
    al = [nanmean_or_nan([f(r["alive_end"]) for r in rs if int(r["gen"]) >= 200]) for rs in rows.values()]
    rt = [nanmean_or_nan([f(r["ret"]) for r in rs if int(r["gen"]) >= 200]) for rs in rows.values()]
    print(f"  {d}: alive {np.mean(al):.4f} ret {np.nanmean(rt):.4f} (n {len(al)})  numbers.txt {NUM.get(f'V.cal_means.{d}.alive'):.4f} {NUM.get(f'V.cal_means.{d}.ret'):.4f}")
e = []
for a in ("P", "PC", "PN", "PI", "RC", "PCshuf"):
    for b in range(3):
        for r in csv.DictReader(open(os.path.join(J, f"e3c_{a}_b3s{b}", "log.csv"), newline="")):
            if int(r["gen"]) < 10:
                e.append(f(r["ret"]))
print(f"  b3 ret gens 0-9: {np.nanmean(e):.4f}  numbers.txt {NUM.get('V.b3_ret_gen0_9'):.4f}")
