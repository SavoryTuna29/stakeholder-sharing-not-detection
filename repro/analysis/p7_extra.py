"""Paper 7 post-scoring numbers (written after scoring; not part of a frozen scorer).
  - calibration / pilot table (runs/pilot/*: throwaway seeds _cal_b2s1..3, excluded from every result): per setting and
    seed, late-window (generations 200-299) ret, steal, refuse, detect_gap_fam, alive, and the pass/fail of the
    pre-declared E3b calibration criterion;
  - batch 3 trajectories: mean ret per generation per arm (mean over 30 tags) for the figure;
  - E3b (batch 2) village cells at both settings: ret, steal, refuse, alive, detect_gap_fam, disc.
Writes runs/p7_extra.json; --figs DIR writes fig_ret_traj.png and fig_ret_arms.png.
  python analysis/p7_extra.py [--figs DIR]"""
import argparse
import csv
import json
import math
import os

import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B3 = ["P", "PC", "PN", "PI", "RC", "PCshuf"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def by_tag(path):
    out = {}
    for r in csv.DictReader(open(path)):
        out.setdefault(r["tag"], []).append(r)
    return out


def late_mean(rows, k):
    v = [num(r[k]) for r in rows if int(r["gen"]) >= 200 and r.get("world", "A") == "A"]
    v = [x for x in v if not math.isnan(x)]
    return float(np.mean(v)) if v else math.nan


def pilot():
    out = {}
    for d in sorted(os.listdir(os.path.join(H, "runs", "pilot"))):
        L = by_tag(os.path.join(H, "runs", "pilot", d, "log.csv"))
        rows = {}
        for tag, lr in L.items():
            v = {k: late_mean(lr, k) for k in ("ret", "steal_att", "refuse", "detect_gap_fam", "alive_end")}
            v["cal_pass"] = bool(0.1 <= v["steal_att"] <= 0.7 and v["detect_gap_fam"] > 0.02 and v["alive_end"] >= 0.3)
            rows[tag] = v
        out[d] = rows
    return out


def b3_traj():
    T = {}
    for arm in B3:
        acc = {}
        for b in range(3):
            for tag, lr in by_tag(os.path.join(H, "runs", "j2live", f"e3c_{arm}_b3s{b}", "log.csv")).items():
                for r in lr:
                    acc.setdefault(int(r["gen"]), []).append(num(r["ret"]))
        T[arm] = [float(np.nanmean(acc[g])) if not all(math.isnan(x) for x in acc[g]) else math.nan for g in sorted(acc)]
    return T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figs", default="")
    a = ap.parse_args()
    P = pilot()
    T = b3_traj()
    out = dict(pilot=P, b3_ret_by_gen={k: [round(x, 4) for x in v] for k, v in T.items()},
               cal_seeds_passing={d: int(sum(v["cal_pass"] for v in rows.values())) for d, rows in P.items()})
    json.dump(out, open(os.path.join(H, "runs", "p7_extra.json"), "w"), indent=1)
    for d, n in out["cal_seeds_passing"].items():
        print(d, "seeds passing", n, "/", len(P[d]))
    if a.figs:
        figs(T, a.figs)


def figs(T, od):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(od, exist_ok=True)
    col = {"P": "#2a78b5", "PC": "#c0392b", "PN": "#1e8f5a", "PI": "#d68910", "RC": "#7a7a7a", "PCshuf": "#8e44ad"}
    lab = {"P": "P: intact", "PC": "PC: both links cut", "PN": "PN: no death", "PI": "PI: free investment",
           "RC": "RC: cut + random pairing", "PCshuf": "PCshuf: cut + shuffled records"}
    fig, ax = plt.subplots(figsize=(6.6, 3.8), dpi=150)
    for arm in B3:
        y = np.array(T[arm])
        k = 10
        ys = np.convolve(np.nan_to_num(y, nan=np.nanmean(y)), np.ones(k) / k, mode="valid")
        ax.plot(np.arange(len(ys)) + k - 1, ys, color=col[arm], lw=1.8, label=lab[arm])
    ax.axvspan(200, 299, color="#eeeeee", zorder=0)
    ax.text(203, 0.02, "scored window", fontsize=7, color="#555555")
    ax.set_xlabel("generation")
    ax.set_ylabel("carrier's returned share of the kill\n(mean of 30 seeds, 10-gen rolling)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper right")
    fig.tight_layout(); fig.savefig(os.path.join(od, "fig_ret_traj.png")); plt.close(fig)


if __name__ == "__main__":
    main()
