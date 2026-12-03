"""Batch 11 (EXPLORATORY; designs/b11_invasion.md): would a gossip-refusing mutant be favoured? Paper 7 review 2 (M3).
For each evolved final population (genomes at generation 300) of one environment:
  GC  (batch 4: persistent partners, stakeholder link intact, clean complete gossip)  -> runs/j2live/e4g_GC_b4g*/<tag>/
  RG  (batch 9: random partners, link cut, clean complete gossip)                       -> runs/j2live/e4h_RG_b9g*/<tag>/
we mark a random 10% of agents as "mutants" and plant on top of their evolved policy: refusal + s whenever the gossip
input is negative (capped at 1); s = 0 is the placebo (marked, nothing planted). The village is played G_PER
generations with genomes fixed (no reproduction), with the environment's settings. Readout per population: mean
fitness of mutants minus mean fitness of residents, averaged over generations. The invasion effect of strength s is
that difference minus the placebo difference (same seeds, same mutant sets), paired over populations.
Repo copy: identical to the run script except that it reads the shipped generation-300 genomes from ../runs/init/.
Uses the frozen simulators e4g_sim.py / e4h_sim.py (village() with a policy wrapper); consumes its own seeds.
  python b11_invasion.py --env GC|RG --s 0.2 [--gper 4] --outdir DIR   (--device is accepted and ignored)"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS = {"GC": dict(sim="e4g_sim", glob="e4g_GC_b4g*", PERSIST=True, GOSSIP_K=8, GOSSIP_SD=0.0, GOSSIP_MODE=0),
            "RG": dict(sim="e4h_sim", glob="e4h_RG_b9g*", PERSIST=False, NODEATH=True, INV_FREE=True, GOSSIP_K=8,
                       GOSSIP_SD=0.0, GOSSIP_MODE=0)}


def boot(x, seed=12345):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True, choices=tuple(SETTINGS))
    ap.add_argument("--s", type=float, required=True)
    ap.add_argument("--gper", type=int, default=4)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--rule", default="gossip", choices=("gossip", "own"),
                    help="gossip: refuse + s when the gossip input is negative; own: refuse + s when the agent's own "
                         "record of the partner's bad acts is non-zero (input log1p(gn) > 0) -- own-record detection")
    a = ap.parse_args()
    cfg = SETTINGS[a.env]
    sys.path.insert(0, HERE)
    S = __import__(cfg["sim"])
    for k, v in cfg.items():
        if k.isupper():
            setattr(S, k, v)
    paths = sorted(glob.glob(os.path.join(HERE, "..", "runs", "init", cfg["glob"])))  # repro: shipped g300 genomes
    paths = [p for p in paths if not p.endswith("_msi")]
    pops = []
    for d in paths:
        for t in sorted(glob.glob(os.path.join(d, "_b*"))):
            pops.append((os.path.basename(t), np.load(os.path.join(t, "genomes.npz"))["g300"].astype(float)))
    res = {}
    for i, (tag, G) in enumerate(pops):
        n = len(G)
        mk = np.zeros(n, bool)
        mk[np.random.default_rng(5000 + i).choice(n, n // 10, replace=False)] = True
        out = {}
        for s in (0.0, a.s):
            S.SHUF_RNG = np.random.default_rng(7000 + i)
            rng = np.random.default_rng(6000 + i)  # same village draws for placebo and planted

            def pol(X, aa, bb, s=s):
                o = S.policy(G, aa, X)
                trig = (X[:, 4] < 0) if a.rule == "gossip" else (X[:, 1] > 0)
                o[:, S.REF] = np.minimum(1.0, o[:, S.REF] + s * trig * mk[aa])
                return o
            diffs = []
            for _ in range(a.gper):
                fit, _o = S.village(G, rng, pol=pol)
                diffs.append(float(fit[mk].mean() - fit[~mk].mean()))
            out[s] = float(np.mean(diffs))
        res[tag] = dict(placebo=out[0.0], planted=out[a.s], effect=out[a.s] - out[0.0])
    eff = [v["effect"] for v in res.values()]
    summary = dict(env=a.env, s=a.s, rule=a.rule, gper=a.gper, n=len(eff), effect=dict(mean=float(np.mean(eff)), ci=boot(eff),
                   pos=int(sum(e > 0 for e in eff))), placebo_mean=float(np.mean([v["placebo"] for v in res.values()])))
    os.makedirs(a.outdir, exist_ok=True)
    json.dump(dict(summary=summary, per_pop=res), open(os.path.join(a.outdir, "invasion.json"), "w"), indent=1)
    json.dump(dict(minutes=0, env=a.env, s=a.s), open(os.path.join(a.outdir, "config.json"), "w"))
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
