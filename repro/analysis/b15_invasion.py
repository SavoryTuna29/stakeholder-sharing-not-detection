"""Batch 15 calibration (EXPLORATORY; designs/b15_cheats_pay.md): in a parasite world (e4l_sim.py), would a refusal
rule invade the evolved residents? Same method as batch 11 (b11_invasion.py) with parasites present:
For each evolved population (resident genomes at generation GEN of <dir>/<tag>/genomes.npz), mark a random 10% of
the RESIDENTS as mutants and plant refusal + s on top of their evolved policy, when the trigger holds:
  own:    the agent's own record of the partner's bad acts is non-zero (X[:,1] > 0)
  gossip: the gossip input is negative (X[:,4] < 0)
s = 0 is the placebo (same mutants, same village draws). Village played GPER generations with genomes fixed and the
same world settings (--set, as in the evolution run). Readout per population: mean fitness of mutants minus residents
(non-mutant residents; parasites excluded), averaged over generations; effect = planted minus placebo, paired over
populations, bootstrap 95% CI.
  python b15_invasion.py --runs 'GLOB_OF_RUN_DIRS' --s 0.2 --rule own [--gper 20] [--gen 300] --outdir DIR --set K=V ..."""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def boot(x, seed=12345):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--s", type=float, required=True)
    ap.add_argument("--rule", required=True, choices=("own", "gossip"))
    ap.add_argument("--gper", type=int, default=20)
    ap.add_argument("--gen", type=int, default=300)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--set", nargs="*", default=[])
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    sys.path.insert(0, HERE)
    import e4l_sim as S
    for kv in a.set:
        k, v = kv.split("=")
        cur = getattr(S, k)
        setattr(S, k, bool(int(v)) if isinstance(cur, bool) else type(cur)(float(v)) if not isinstance(cur, str) else v)
    pops = []
    for d in sorted(glob.glob(a.runs if os.path.isabs(a.runs) else os.path.join(HERE, a.runs))):
        for t in sorted(glob.glob(os.path.join(d, "_*"))):
            if os.path.isfile(os.path.join(t, "genomes.npz")):
                pops.append((os.path.relpath(t, HERE), np.load(os.path.join(t, "genomes.npz"))[f"g{a.gen}"].astype(float)))
    res = {}
    for i, (tag, Gr) in enumerate(pops):
        nr = len(Gr)
        G = np.vstack([Gr, np.zeros((S.PARA_N, Gr.shape[1]))])
        mk = np.zeros(len(G), bool)
        mk[np.random.default_rng(5000 + i).choice(nr, nr // 10, replace=False)] = True
        res_mask = np.zeros(len(G), bool); res_mask[:nr] = True
        out = {}
        for s in (0.0, a.s):
            S.SHUF_RNG = np.random.default_rng(7000 + i)
            rng = np.random.default_rng(6000 + i)

            def pol(X, aa, bb, s=s):
                o = S.policy(G, aa, X)
                trig = (X[:, 4] < 0) if a.rule == "gossip" else (X[:, 1] > 0)
                o[:, S.REF] = np.minimum(1.0, o[:, S.REF] + s * trig * mk[aa])
                return o
            diffs = []
            for _ in range(a.gper):
                fit, _o = S.village(G, rng, pol=pol)
                diffs.append(float(fit[mk].mean() - fit[res_mask & ~mk].mean()))
            out[s] = float(np.mean(diffs))
        res[tag] = dict(placebo=out[0.0], planted=out[a.s], effect=out[a.s] - out[0.0])
    eff = [v["effect"] for v in res.values()]
    summary = dict(runs=a.runs, s=a.s, rule=a.rule, gper=a.gper, set=a.set, n=len(eff),
                   effect=dict(mean=float(np.mean(eff)), ci=boot(eff), pos=int(sum(e > 0 for e in eff))),
                   placebo_mean=float(np.mean([v["placebo"] for v in res.values()])))
    os.makedirs(a.outdir, exist_ok=True)
    json.dump(dict(summary=summary, per_pop=res), open(os.path.join(a.outdir, "invasion.json"), "w"), indent=1)
    json.dump(dict(minutes=0, runs=a.runs, s=a.s, rule=a.rule), open(os.path.join(a.outdir, "config.json"), "w"))
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
