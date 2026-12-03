"""Batch 2 scorer (designs/b2_batch2.md; frozen with it).
  python b2_score.py [--root runs/j2live] [--out runs/b2_score.json] [--parts E1B,E3B]
E1b jobs: runs/j2live/e1b_<arm>_b2e<block>/ (log.csv, transfer.csv; tag column). E3b jobs: runs/j2live/e3b_<arm>_b2t<block>/
(log.csv, test_summary.csv, test.csv; tag column); E3B5 = the same arms at calibration setting c5 in
runs/j2live/e3b5_<arm>_b2t<block>/. E3b is EXPLORATORY: its calibration failed (designs/b2_e3b_calibration.md). A part is "pending" until every job of its arms has finished
(config.json has "minutes"). Every readout a prediction uses goes through score_guard.require (b1 deviation D1):
a missing readout stops the scorer instead of scoring NaN. Bootstrap B = 10000, seed 12345."""
import argparse
import csv
import json
import math
import os

import numpy as np

from score_guard import require

B = 10000
E1_TAGS = [f"_b2e{i:02d}" for i in range(30)]
E1_BLOCKS = 3
E3_TAGS = [f"_b2t{i:02d}" for i in range(30)]
E3_BLOCKS = 3
E1_ARMS = ["k0", "k4", "k8", "k16", "k32", "k64", "k128", "kinf", "k64p1", "k64p25", "f16", "f64"]
E3_ARMS = ["A", "B", "C", "Ashuf", "Bshuf", "Anc"]


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


class Cells:
    """cell(arm)[tag] = dict of readouts (or None while the job is unfinished). Same interface as b1_score.Data, so
    score_guard.require works on it."""

    def __init__(self):
        self.c = {}

    def cell(self, arm):
        return self.c[arm]

    def vals(self, arm, key):
        return {t: v[key] for t, v in self.c[arm].items() if v is not None and not v.get("extinct")
                and key in v and not math.isnan(v[key])}


def done(d):
    try:
        return "minutes" in json.load(open(os.path.join(d, "config.json")))
    except Exception:
        return False


def rows_by_tag(path):
    out = {}
    for r in csv.DictReader(open(path)):
        out.setdefault(r["tag"], []).append(r)
    return out


# ---------------------------------------------------------------- E1b readouts per tag
def e1_load(root):
    c = Cells()
    for arm in E1_ARMS:
        c.c[arm] = {t: None for t in E1_TAGS}
        for b in range(E1_BLOCKS):
            d = os.path.join(root, f"e1b_{arm}_b2e{b}")
            if not done(d):
                continue
            L, T = rows_by_tag(os.path.join(d, "log.csv")), rows_by_tag(os.path.join(d, "transfer.csv"))
            for tag, lr in L.items():
                g_end = max(int(r["gen"]) for r in lr)
                late = [r for r in lr if int(r["gen"]) >= 2 * (g_end + 1) // 3]  # last third (200..299 at 300 gens)
                tr = T[tag]
                last = max(tr, key=lambda r: int(r["gen"]))
                m = lambda k: float(np.nanmean([fnum(r[k]) for r in late]))  # noqa: E731
                c.c[arm][tag] = dict(R=m("R"), p=m("p"), lt=m("lt"), TR=fnum(last["TR"]), TC=fnum(last["TC"]),
                                     TR5=fnum(last["TR5"]), g_end=g_end,
                                     R_curve=[fnum(r["R"]) for r in sorted(lr, key=lambda r: int(r["gen"]))])
    return c


def boot_ci(x, rng):
    x = np.asarray(x, float)
    if len(x) < 2:
        return [math.nan, math.nan]
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def mci(d, arm, key, rng):
    v = list(d.vals(arm, key).values())
    return dict(mean=float(np.mean(v)) if v else math.nan, ci=boot_ci(v, rng), n=len(v))


def paired(d, a1, a2, key, rng):
    v1, v2 = d.vals(a1, key), d.vals(a2, key)
    ts = sorted(set(v1) & set(v2))
    x = np.array([v1[t] - v2[t] for t in ts])
    return dict(mean=float(x.mean()) if len(x) else math.nan, ci=boot_ci(x, rng), n=len(x),
                pos=int((x > 0).sum()))


def complete(d, arms):
    return all(all(v is not None for v in d.cell(a).values()) for a in arms)


def part_e1b(root, rng):
    d = e1_load(root)
    if not complete(d, E1_ARMS):
        return "pending"
    for k in ("R", "TR", "TC", "p", "lt"):
        require(d, E1_ARMS, k)
    # normalised transfer per tag: (TR - TR_k0) / (TC - TR_k0), paired on the tag (same world, same TC)
    k0 = d.vals("k0", "TR")
    for arm in E1_ARMS:
        for t, v in d.cell(arm).items():
            v["NT"] = (v["TR"] - k0[t]) / (v["TC"] - k0[t])
    require(d, E1_ARMS, "NT")
    dose = ["k4", "k8", "k16", "k32", "k64"]
    nt = {a: mci(d, a, "NT", rng) for a in E1_ARMS}
    c_beyond = paired(d, "k64p1", "k16", "TR", rng)
    c_R = paired(d, "kinf", "k64p1", "R", rng)
    c_TR = paired(d, "k64p1", "kinf", "TR", rng)
    c_alloc = paired(d, "k64p1", "k64", "TR", rng)
    c_memo = paired(d, "k64p25", "k16", "R", rng)
    c_f16 = paired(d, "f16", "k0", "TR", rng)
    lt = {a: mci(d, a, "lt", rng) for a in E1_ARMS}
    p = {a: mci(d, a, "p", rng) for a in E1_ARMS}
    tcgap = paired(d, "kinf", "k0", "TC", rng)  # TC is the same in every arm (common to the tag): must be exactly 0
    beat = {a: int(sum(1 for t, v in d.cell(a).items() if v["TR"] > v["TC"])) for a in E1_ARMS}
    hits = {
        "E1-1": c_beyond["mean"] > 0 and c_beyond["ci"][0] > 0,
        "E1-2": all(nt[a]["mean"] < nt[b]["mean"] for a, b in zip(dose, dose[1:])),
        "E1-3": c_R["mean"] > 0 and c_R["ci"][0] > 0 and c_TR["mean"] > 0 and c_TR["ci"][0] > 0,
        "E1-4": c_alloc["mean"] > 0 and c_alloc["ci"][0] > 0,
        "E1-5": c_memo["mean"] > 0 and c_memo["ci"][0] > 0,
        "E1-6": lt["f16"]["mean"] < math.log(10.0) and lt["f64"]["mean"] < math.log(10.0)
                and c_f16["mean"] < 0.02 and c_f16["ci"][1] < 0.05,
        "E1-7": sum(beat.values()) == 0,
    }
    return dict(hits=hits, NT=nt, TR={a: mci(d, a, "TR", rng) for a in E1_ARMS}, R={a: mci(d, a, "R", rng) for a in E1_ARMS},
                p=p, lt=lt, beyond16=c_beyond, kinf_minus_k64p1_R=c_R, k64p1_minus_kinf_TR=c_TR, alloc=c_alloc,
                memo_R=c_memo, f16_minus_k0_TR=c_f16, TC_identity=tcgap, TR_above_TC=beat)


# ---------------------------------------------------------------- E3b readouts per tag
def e3_load(root, prefix):
    c = Cells()
    for arm in E3_ARMS:
        c.c[arm] = {t: None for t in E3_TAGS}
        c.c[arm + "@rand"] = {t: None for t in E3_TAGS}
        for b in range(E3_BLOCKS):
            d = os.path.join(root, f"{prefix}_{arm}_b2t{b}")
            if not done(d):
                continue
            L = rows_by_tag(os.path.join(d, "log.csv"))
            S = rows_by_tag(os.path.join(d, "test_summary.csv"))
            Tt = rows_by_tag(os.path.join(d, "test.csv"))
            for tag, lr in L.items():
                g_end = max(int(r["gen"]) for r in lr)
                late = [r for r in lr if int(r["gen"]) >= 2 * (g_end + 1) // 3 and r["world"] == "A"]
                m = lambda k: float(np.nanmean([fnum(r[k]) for r in late])) if late else math.nan  # noqa: E731
                for pop, key in (("evolved", arm), ("random", arm + "@rand")):
                    gen = g_end + 1 if pop == "evolved" else max(int(r["gen"]) for r in S[tag])
                    srow = {r["cond"]: r for r in S[tag] if r["pop"] == pop and int(r["gen"]) == gen}
                    per = {(r["cond"], r["type"]): r for r in Tt[tag] if r["pop"] == pop and int(r["gen"]) == gen}
                    v = dict(pay=fnum(srow["normal"]["pay_all"]), exploit=fnum(srow["normal"]["exploit"]),
                             fd=fnum(srow["normal"]["false_distrust"]), forgive=fnum(srow["normal"]["forgive"]),
                             exploit_shuf=fnum(srow["shuf"]["exploit"]))
                    sh = fnum(per[("normal", "honest")]["send"])
                    sbad = (fnum(per[("normal", "fake")]["send"]) + fnum(per[("normal", "alld")]["send"])) / 2
                    v["disc"] = sh - sbad  # discrimination: send to the honest cooperator minus to the cheaters
                    shs = fnum(per[("shuf", "honest")]["send"])
                    sbs = (fnum(per[("shuf", "fake")]["send"]) + fnum(per[("shuf", "alld")]["send"])) / 2
                    v["disc_shuf"] = shs - sbs
                    if pop == "evolved":
                        v.update(steal=m("steal_att"), dgf=m("detect_gap_fam"), alive=m("alive_end"), ret=m("ret"))
                    c.c[key][tag] = v
    return c


def part_e3b(root, rng, cal_pass, prefix):
    d = e3_load(root, prefix)
    if not complete(d, E3_ARMS):
        return "pending"
    for k in ("pay", "exploit", "fd", "disc", "disc_shuf"):
        require(d, E3_ARMS + ["A@rand"], k)
    require(d, ["A", "Ashuf", "C", "Anc"], "dgf")
    disc = {a: mci(d, a, "disc", rng) for a in E3_ARMS + ["A@rand"]}
    pay = {a: mci(d, a, "pay", rng) for a in E3_ARMS + ["A@rand"]}
    c1 = paired(d, "A", "B", "disc", rng)
    c1p = paired(d, "A", "B", "pay", rng)
    c2 = paired(d, "A", "A@rand", "disc", rng)
    c3 = paired(d, "A", "Ashuf", "disc", rng)
    for t, v in d.cell("A").items():
        v["shuf_drop"] = v["disc"] - v["disc_shuf"]
    for t, v in d.cell("A@rand").items():
        v["shuf_drop"] = v["disc"] - v["disc_shuf"]
    c4 = paired(d, "A", "A@rand", "shuf_drop", rng)
    c5 = paired(d, "C", "A", "pay", rng)
    c6 = paired(d, "A", "Anc", "disc", rng)
    dgf = mci(d, "A", "dgf", rng)
    hits = {
        "E3-1": c1["mean"] > 0 and c1["ci"][0] > 0,
        "E3-2": c2["mean"] > 0 and c2["ci"][0] > 0,
        "E3-3": c3["mean"] > 0 and c3["ci"][0] > 0,
        "E3-4": c4["mean"] > 0 and c4["ci"][0] > 0,
        "E3-5": c5["mean"] > 0 and c5["ci"][0] > 0,
        "E3-6": c6["mean"] > 0 and c6["ci"][0] > 0,
        "E3-7": dgf["mean"] > 0.02 and dgf["ci"][0] > 0,
    }
    return dict(setting=prefix, status="confirmatory" if cal_pass else "EXPLORATORY (calibration failed)", hits=hits, disc=disc, pay=pay,
                A_minus_B_disc=c1, A_minus_B_pay=c1p, A_minus_rand_disc=c2, A_minus_Ashuf_disc=c3, shuf_drop_A_vs_rand=c4,
                C_minus_A_pay=c5, A_minus_Anc_disc=c6, A_detect_gap_fam=dgf,
                exploit={a: mci(d, a, "exploit", rng) for a in E3_ARMS + ["A@rand"]},
                false_distrust={a: mci(d, a, "fd", rng) for a in E3_ARMS + ["A@rand"]},
                A_steal=mci(d, "A", "steal", rng), A_alive=mci(d, "A", "alive", rng), A_ret=mci(d, "A", "ret", rng))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b2_score.json"))
    ap.add_argument("--parts", default="E1B,E3B,E3B5")
    ap.add_argument("--cal-pass", type=int, default=0, help="E3b calibration verdict (designs/b2_e3b_calibration.md): FAIL")
    a = ap.parse_args()
    res = {}
    for k in a.parts.split(","):
        rng = np.random.default_rng(12345)
        res[k] = (part_e1b(a.root, rng) if k == "E1B" else
                  part_e3b(a.root, rng, bool(a.cal_pass), "e3b" if k == "E3B" else "e3b5"))
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    for k, v in res.items():
        print(k, "pending" if v == "pending" else {h: ("HIT" if x else "miss") for h, x in v["hits"].items()})


if __name__ == "__main__":
    main()
