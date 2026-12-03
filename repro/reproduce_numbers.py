"""Re-derive every number quoted in paper.md from the run outputs in runs/ (numpy; matplotlib only for --figs).

    python reproduce_numbers.py [--figs]     # prints each number with its paper label, writes numbers.json

Checks each frozen file's SHA-256 against its registered hash file, runs the frozen scorers unchanged, and collects:
  E.   b2_score_d1.py (= frozen b2_score.py + dated deviation D1)  E3b, batch 2, EXPLORATORY (tags _b2t00.._b2t29)
       E.E3B = setting "persistence only", E.E3B5 = setting c5
  F.   b3_score.py                       batch 3 stakeholder test, confirmatory (tags _b3s00.._b3s29)
  G.   b4_score.py                       batch 4 gossip test (Study 3), confirmatory (tags _b4g00.._b4g59)
  K.   b7_score.py                       batch 7, partner-fixed shuffled-gossip control (tags _b7g00.._b7g59)
  S.   b3a_score.py                      ST-7 addendum, 100 new seeds (tags _b3a00.._b3a99)
  N.   b9_score.py                       batch 9, clean gossip with random partners (tags _b9g00.._b9g99)
  M.   analysis/p7_feedback.py           batch 8, stakeholder-feedback check (exploratory; e3d re-runs of _b3s00.._b3s09)
  X.   analysis/p7_extra.py              post hoc: calibration/pilot table, batch 3 trajectories
  R.   this script                       exploratory amd-3 replicate of arms P, PC, PI, RC: byte identity with intel-1
  V.   analysis/p7_review.py             post hoc numbers added after review 1 (contrasts, sensitivity, genome probe)
  Q.   analysis/p7_posctl.py             positive control for the Study 3 readout (planted gossip rule), exploratory
  T.   this script                       exploratory intel-1 replicate of Studies 3 and 3b: byte identity with amd-3
  C.   this script                       hashes and run counts
Interval values are {mean, ci: [2.5%, 97.5%], n[, pos]} (percentile bootstrap over seed tags, B 10000, seed 12345).
"""
import hashlib
import json
import os
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
REG = {"b2_score.py": ("b2_batch2.sha256", "b2_score.py"), "score_guard.py": ("b2_batch2.sha256", "score_guard.py"),
       "sim/e3b_sim.py": ("b2_batch2.sha256", "e3b_sim.py"), "b3_score.py": ("b3_stakeholder.sha256", "b3_score.py"),
       "readout_guard.py": ("b3_stakeholder.sha256", "readout_guard.py"), "sim/e3c_sim.py": ("b3_stakeholder.sha256", "e3c_sim.py"),
       "b4_score.py": ("b4_gossip.sha256", "b4_score.py"), "sim/e4g_sim.py": ("b4_gossip.sha256", "e4g_sim.py"),
       "b7_score.py": ("b7_fixed_shuffle.sha256", "b7_score.py"), "sim/e4h_sim.py": ("b7_fixed_shuffle.sha256", "e4h_sim.py"),
       "b3a_score.py": ("b3a_st7_addendum.sha256", "b3a_score.py"),
       "b9_score.py": ("b9_random_partner_gossip.sha256", "b9_score.py")}
OUT = {}


def registered(regfile, name):
    for line in open(os.path.join(H, "..", "prereg", regfile)):
        p = line.split()
        if len(p) == 2 and p[1].lstrip("*") == name:
            return p[0]
    raise SystemExit(f"{name} not in {regfile}")


def run(args):
    subprocess.run([sys.executable] + args, cwd=H, check=True, stdout=subprocess.DEVNULL,
                   env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=os.path.join(H, "sim")))


def flat(prefix, d, depth=0):
    for k, v in d.items():
        key = f"{prefix}.{k}"
        if isinstance(v, dict) and not ({"mean", "ci"} <= set(v)) and depth < 3:
            flat(key, v, depth + 1)
        else:
            OUT[key] = v


def main():
    for path, (reg, name) in REG.items():
        h = hashlib.sha256(open(os.path.join(H, path), "rb").read()).hexdigest()
        ok = h == registered(reg, name)
        OUT[f"C.sha.{name}"] = dict(sha256=h, matches_registered=ok)
        if not ok:
            raise SystemExit(f"{path} does not match its registered hash")
    run(["b2_score_d1.py"])
    e = json.load(open(os.path.join(H, "runs", "b2_score.json")))
    for part in ("E3B", "E3B5"):
        flat(f"E.{part}", e[part])
    OUT["E.d1_excluded"] = json.load(open(os.path.join(H, "runs", "b2_score_d1_excluded.json")))
    run(["b3_score.py"])
    flat("F", json.load(open(os.path.join(H, "runs", "b3_score.json"))))
    run(["b7_score.py"])  # Study 3 control (batch 7, partner-fixed shuffled gossip)
    flat("K", json.load(open(os.path.join(H, "runs", "b7_score.json"))))
    run(["b9_score.py"])  # batch 9, random-partner gossip
    flat("N", json.load(open(os.path.join(H, "runs", "b9_score.json"))))
    run(["analysis/p7_feedback.py"])  # batch 8, stakeholder-feedback manipulation check (exploratory)
    flat("M", json.load(open(os.path.join(H, "runs", "p7_feedback.json"))))
    run(["b3a_score.py"])  # ST-7 addendum (100 new seeds)
    flat("S", json.load(open(os.path.join(H, "runs", "b3a_score.json"))))
    run(["b4_score.py"])  # Study 3 (batch 4)
    flat("G", json.load(open(os.path.join(H, "runs", "b4_score.json"))))
    run(["analysis/p7_extra.py"] + (["--figs", "../figs"] if "--figs" in sys.argv else []))
    x = json.load(open(os.path.join(H, "runs", "p7_extra.json")))
    OUT["X.cal_seeds_passing"] = x["cal_seeds_passing"]
    flat("X.pilot", x["pilot"])
    # R. exploratory cross-class replicate (arms P, PC, PI, RC on amd-3): byte comparison with the intel-1 runs
    rd = os.path.join(H, "runs", "amd3_replicate")
    if os.path.isdir(rd):
        same = [open(os.path.join(rd, d, f), "rb").read() == open(os.path.join(H, "runs", "j2live", d, f), "rb").read()
                for d in sorted(os.listdir(rd)) for f in ("log.csv", "test.csv")]
        OUT["R.amd3_files_identical"] = dict(identical=sum(same), of=len(same))
    run(["analysis/p7_review.py"])  # V. post hoc numbers added after red-team review 1
    flat("V", json.load(open(os.path.join(H, "runs", "p7_review.json"))))
    run(["analysis/p7_posctl.py"])  # Q. positive control (runs the village with fixed genomes, about 30 s)
    flat("Q", json.load(open(os.path.join(H, "runs", "p7_posctl.json"))))
    rd2 = os.path.join(H, "runs", "intel1_replicate")  # T. exploratory intel-1 replicate of Studies 3 and 3b (amd-3 originals)
    if os.path.isdir(rd2):
        for pre, key in (("e4g", "T.study3"), ("e4h", "T.study3b")):
            same = [open(os.path.join(rd2, d, f), "rb").read() == open(os.path.join(H, "runs", "j2live", d, f), "rb").read()
                    for d in sorted(os.listdir(rd2)) if d.startswith(pre) for f in ("log.csv", "test.csv")]
            OUT[key + "_files_identical"] = dict(identical=sum(same), of=len(same))
    jd = os.path.join(H, "runs", "j2live")
    OUT["C.jobs"] = dict(e3b=sum(d.startswith("e3b") for d in os.listdir(jd)), e3c=sum(d.startswith("e3c") for d in os.listdir(jd)), e4g=sum(d.startswith("e4g") for d in os.listdir(jd)), e4h=sum(d.startswith("e4h") for d in os.listdir(jd)))
    json.dump(OUT, open(os.path.join(H, "numbers.json"), "w"), indent=1, default=float)
    for k, v in OUT.items():
        print(k, json.dumps(v, default=float))


if __name__ == "__main__":
    main()
