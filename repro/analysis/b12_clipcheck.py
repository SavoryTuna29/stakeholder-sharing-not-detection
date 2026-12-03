"""Batch 12 GC addendum A2 check (lead 12-03): why is e4i_GC*_b12GC5/_b4g56 byte-identical across g / inert / fixg?
Re-runs one population with the frozen e4i_sim.py and the arm's shipped --set, with policy() wrapped so every
call is also evaluated without the gene. Counts, over all calls with the gene live:
  neg   = rows whose gossip input X[:,4] < 0 (the gene's trigger),
  act   = neg rows with gr > 0 (the gene adds to REF),
  moved = act rows where the gene actually changed REF (base REF < 1.0 in float64, i.e. not already clipped).
Also counts rows where X[:,4] != 0 at all. First checks that the re-run log.csv is byte-identical to the shipped
one, so the counts describe the scored run. Diagnostic only; output not used by any scorer.
  python b12_clipcheck.py ARM TAG    (ARM in GCg GCfixg GCinert; TAG e.g. _b4g56)"""
import json, os, sys, tempfile
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")  # repo copy: run from repro/
sys.path.insert(0, os.path.join(HERE, "sim"))
os.chdir(HERE)
import e4i_sim as S

arm, tag = sys.argv[1], sys.argv[2]
blk = {f"_b4g{i:02d}": f"b12GC{i // 10}" for i in range(60)}[tag]
ship = os.path.join("runs", "j2live", f"e4i_{arm}_{blk}")
cfg = json.load(open(os.path.join(ship, "config.json")))
orig = S.policy
st = dict(calls=0, rows=0, x4nz=0, neg=0, act=0, moved=0, max_shift=0.0, min_base_ref_act=1.0)


def wrapped(G, a, X):
    o = orig(G, a, X)
    st["calls"] += 1; st["rows"] += len(a); st["x4nz"] += int((X[:, 4] != 0).sum())
    if S.GR_GENE and G.shape[1] > S.D:
        inert = S.GR_INERT; S.GR_INERT = True
        base = orig(G, a, X)
        S.GR_INERT = inert
        neg = X[:, 4] < 0; act = neg & (G[a, S.D] > 0)
        st["neg"] += int(neg.sum()); st["act"] += int(act.sum())
        if act.any():
            st["min_base_ref_act"] = min(st["min_base_ref_act"], float(base[act, S.REF].min()))
            gene_on = np.minimum(1.0, base[:, S.REF] + np.maximum(0.0, G[a, S.D]) * neg)
            st["moved"] += int((act & (gene_on != base[:, S.REF])).sum())
            st["max_shift"] = max(st["max_shift"], float(np.abs(gene_on - base[:, S.REF]).max()))
    return o


S.policy = wrapped
out = tempfile.mkdtemp()
sys.argv = ["e4i_sim.py", "--world", cfg["world"], "--gens", str(cfg["gens"]), "--n", str(cfg["n"]),
            "--tags", tag, "--outdir", out, "--set"] + [x.replace("runs/j2live/", "runs/init/") for x in cfg["set"]]
S.main()
same = open(os.path.join(out, tag, "log.csv"), "rb").read() == open(os.path.join(ship, tag, "log.csv"), "rb").read()
print(json.dumps(dict(arm=arm, tag=tag, rerun_log_byte_identical_to_shipped=same, **st)))
