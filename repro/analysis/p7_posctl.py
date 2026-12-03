"""Paper 7 positive control for the Study 3 readout (after red-team review 1, M3). EXPLORATORY; runs the simulator
(village only, no evolution; about 30 s on one core of the authors' machine).
Takes the final GC genomes of each of the 60 Study 3 seeds and plays G_PER generations of the village with them fixed
(clean, complete gossip; persistent partners; stakeholder link intact), with a hand-coded rule PLANTED on top of the
evolved policy: refusal probability + s whenever the gossip input is negative (capped at 1). s = 0 is the evolved
policy unchanged. The same is done with shuffled gossip (GOSSIP_MODE 2), so the G-1 contrast can be computed for a
policy that uses gossip by construction. Reports, per planted strength s: rep_gap under clean and shuffled gossip
(mean over seeds of the per-seed mean over generations) and the paired clean - shuffled difference with a bootstrap CI.
Writes runs/p7_posctl.json.  python analysis/p7_posctl.py"""
import json
import os
import sys

import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(H, "sim"))
import e4g_sim as S  # noqa: E402

G_PER = 4
STRENGTHS = (0.0, 0.05, 0.2, 0.5)


def boot(x, seed=12345):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def play(G, s, mode, seed):
    S.PERSIST, S.GOSSIP_K, S.GOSSIP_SD, S.GOSSIP_MODE = True, 8, 0.0, mode
    S.SHUF_RNG = np.random.default_rng(seed + 4242)
    rng = np.random.default_rng(seed)

    def pol(X, a, b):
        o = S.policy(G, a, X)
        o[:, S.REF] = np.minimum(1.0, o[:, S.REF] + s * (X[:, 4] < 0))
        return o
    vals = []
    for _ in range(G_PER):
        _, o = S.village(G, rng, pol=pol)
        vals.append(o["rep_gap"])
    v = [x for x in vals if not np.isnan(x)]
    return float(np.mean(v)) if v else float("nan")


def main():
    Z = np.load(os.path.join(H, "runs", "e4g_final_genomes.npz"))
    keys = sorted(k for k in Z.files if k.startswith("GC_"))
    out = {}
    for s in STRENGTHS:
        clean, shuf = [], []
        for i, k in enumerate(keys):
            G = Z[k].astype(float)
            clean.append(play(G, s, 0, 1000 + i))
            shuf.append(play(G, s, 2, 1000 + i))
        c, h = np.array(clean), np.array(shuf)
        ok = ~(np.isnan(c) | np.isnan(h))
        d = c[ok] - h[ok]
        out[f"s{s}"] = dict(rep_clean=float(np.nanmean(c)), rep_shuf=float(np.nanmean(h)),
                            clean_minus_shuf=dict(mean=float(d.mean()), ci=boot(d), n=int(ok.sum())))
        print(s, json.dumps(out[f"s{s}"]))
    json.dump(out, open(os.path.join(H, "runs", "p7_posctl.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
