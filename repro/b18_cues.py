"""Batch 18 secondary: CUE ANALYSIS (designs/b18_detection_evolves.md; method fixed and frozen before scoring).
For one resident population (genomes at generation GEN of <rundir>/<tag>/genomes.npz) in the batch 18 world (e4n_sim,
settings from the run's config.json), play ONE village generation (rng seed 9000 + i) with parasites appended, and
record every STAGE-1 decision (the refuse step: first policy call of each encounter) whose focal is a resident:
features X (6: log1p gp, log1p gn, log1p ni, signal, rep, own energy), partner type (parasite or resident).
  gap      = mean REF probability toward parasites - toward residents (policy outputs, not sampled refusals)
  imp[k]   = gap - gap with feature k permuted across the recorded rows (np.random.default_rng(4242 + k + 10 i))
Importance > 0 means the discrimination uses feature k. Output: JSON {tag: {gap, imp: {feature: value}, rows}}.
  python b18_cues.py --runs 'GLOB' --gen 100 --out FILE"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FEAT = ["gp", "gn", "ni", "sig", "rep", "energy"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--gen", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sys.path.insert(0, HERE)
    import e4n_sim as S
    res = {}
    dirs = sorted(glob.glob(a.runs if os.path.isabs(a.runs) else os.path.join(HERE, a.runs)))
    i = 0
    for d in dirs:
        for t in sorted(glob.glob(os.path.join(d, "_*"))):
            if not os.path.isfile(os.path.join(t, "genomes.npz")):
                continue
            cfg = json.load(open(os.path.join(t, "config.json")))
            for k, v in cfg["consts"].items():
                if hasattr(S, k) and not k.startswith("_"):
                    setattr(S, k, tuple(v) if isinstance(v, list) else v)
            Gr = np.load(os.path.join(t, "genomes.npz"))[f"g{a.gen}"].astype(float)
            nr = len(Gr)
            G = np.vstack([Gr, np.zeros((S.PARA_N, Gr.shape[1]))])
            rec = {"X": [], "a": [], "b": []}
            calls = [0]

            def pol(X, aa, bb):
                o = S.policy(G, aa, X)
                if calls[0] % 2 == 0:  # stage-1 (refuse) call of the encounter
                    m = aa < nr
                    rec["X"].append(X[m].copy()); rec["a"].append(aa[m]); rec["b"].append(bb[m])
                calls[0] += 1
                return o
            S.SHUF_RNG = np.random.default_rng(9500 + i)
            S.village(G, np.random.default_rng(9000 + i), pol=pol)
            X = np.concatenate(rec["X"]); A = np.concatenate(rec["a"]); P = np.concatenate(rec["b"]) >= nr
            def gap(Xm):
                r = S.policy(G, A, Xm)[:, S.REF]
                return float(r[P].mean() - r[~P].mean())
            g0 = gap(X)
            imp = {}
            for k, name in enumerate(FEAT):
                Xp = X.copy()
                Xp[:, k] = Xp[np.random.default_rng(4242 + k + 10 * i).permutation(len(Xp)), k]
                imp[name] = g0 - gap(Xp)
            res[os.path.relpath(t, HERE)] = dict(gap=g0, imp=imp, rows=int(len(X)), para_rows=int(P.sum()))
            i += 1
    json.dump(res, open(a.out, "w"), indent=1)
    print(len(res), "populations")


if __name__ == "__main__":
    main()
