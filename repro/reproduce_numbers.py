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
  W.   analysis/b11_invasion.py          batch 11, invasion tests (exploratory; shipped outputs runs/b11/, re-run and
                                         compared number by number with --rerun-b11, about 15 min)
  Y.   b12_score.py (+ mancheck.py, analysis/b12_clipcheck.py, analysis/b12_gc_explore.py)
                                         batch 12, heritable gossip-refusal gene: RG confirmatory, GC exploratory
  Z.   b13_score.py                      batch 13, GC replication: manipulation gate FAILED, so exploratory only
  AA.  b14_score.py                      batch 14, heritable own-record detection gene (confirmatory)
  AB.  b17_score_d1.py                   batch 17, stakeholder link unbundled (confirmatory; scorer deviation D1)
  AC.  b17r_score.py                     batch 17r, fresh-seed replicate of batch 17 (exploratory)
  AD.  b18_score.py, b18_cues_score.py   batch 18, parasite discrimination evolving in established villages
                                         (confirmatory) and its registered cue analysis (about 2 min)
  AE.  this script                       batch 15 calibration (exploratory): invasion tests (runs/b15inv*_msi.out)
                                         and the stage A2 parasite-discrimination trajectories
  AF.  this script                       batch 12x: batch 12 GC re-run on intel-1, byte identity with amd-3
  AG.  analysis/p7v2_extra.py            exploratory post-scoring numbers for section 6b (after red-team review v2-1)
  Gate results (mancheck.py) are reported under <section>.mancheck.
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
       "b9_score.py": ("b9_random_partner_gossip.sha256", "b9_score.py"),
       "b12_score.py": ("b12_gossip_gene.sha256", "b12_score.py"), "sim/e4i_sim.py": ("b12_gossip_gene.sha256", "e4i_sim.py"),
       "runs/b12_queue_pit.json": ("b12_gossip_gene.sha256", "runs/b12_queue_pit.json"),
       "runs/b12_queue_msi.json": ("b12_gossip_gene.sha256", "runs/b12_queue_msi.json"),
       "b13_score.py": ("b13_gc_replication.sha256", "b13_score.py"), "sim/e4j_sim.py": ("b13_gc_replication.sha256", "e4j_sim.py"),
       "mancheck.py": ("b13_gc_replication.sha256", "mancheck.py"),
       "../prereg/mancheck_b13.json": ("b13_gc_replication.sha256", "designs/mancheck_b13.json"),
       "b14_score.py": ("b14_detection_gene.sha256", "b14_score.py"), "sim/e4k_sim.py": ("b14_detection_gene.sha256", "e4k_sim.py"),
       "../prereg/mancheck_b14.json": ("b14_detection_gene.sha256", "designs/mancheck_b14.json"),
       "b17_score.py": ("b17_stakeholder_unbundled.sha256", "b17_score.py"), "sim/e4m_sim.py": ("b17_stakeholder_unbundled.sha256", "e4m_sim.py"),
       "../prereg/mancheck_b17.json": ("b17_stakeholder_unbundled.sha256", "designs/mancheck_b17.json"),
       "b18_score.py": ("b18_detection_evolves.sha256", "b18_score.py"), "b18_cues.py": ("b18_detection_evolves.sha256", "b18_cues.py"),
       "b18_cues_score.py": ("b18_detection_evolves.sha256", "b18_cues_score.py"), "sim/e4n_sim.py": ("b18_detection_evolves.sha256", "e4n_sim.py"),
       "../prereg/mancheck_b18.json": ("b18_detection_evolves.sha256", "designs/mancheck_b18.json")}
OUT = {}


def hash_match(path, reg_hash):
    """Version 2: the registered hashes were taken over the files as they were on the authors' Windows machine, some
    with CRLF line endings. A checkout may convert line endings, so a file is accepted if its raw bytes, its
    LF-normalised bytes or its CRLF form hash to the registered value. Returns the matching form or None."""
    raw = open(path, "rb").read()
    lf = raw.replace(b"\r\n", b"\n")
    for mode, b in (("raw", raw), ("lf", lf), ("crlf", lf.replace(b"\n", b"\r\n"))):
        if hashlib.sha256(b).hexdigest() == reg_hash:
            return mode
    return None


def registered(regfile, name):
    for line in open(os.path.join(H, "..", "prereg", regfile)):
        p = line.split()
        if len(p) == 2 and p[1].lstrip("*") == name:
            return p[0]
    raise SystemExit(f"{name} not in {regfile}")


def run(args, check=True, capture=False):
    r = subprocess.run([sys.executable] + args, cwd=H, check=check, stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                       env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=os.path.join(H, "sim")), text=True)
    return r


def b11_numbers(d):
    """The numbers of an invasion.json (the 'rule' label was added to the script after the gossip-rule runs)."""
    return dict(summary={k: v for k, v in d["summary"].items() if k != "rule"}, per_pop=d["per_pop"])


def num_summary(line):
    d = json.loads(line)
    return dict(mean=d["effect"]["mean"], ci=d["effect"]["ci"], pos=d["effect"]["pos"], n=d["n"])


def mancheck(spec):
    r = run(["mancheck.py", spec, "--root", "runs/j2live"], check=False, capture=True)
    lines = [ln for ln in r.stdout.splitlines() if not ln.startswith("PASS field")]
    return dict(passed=r.returncode == 0, lines=lines)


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
        mode = hash_match(os.path.join(H, path), registered(reg, name))
        ok = mode is not None
        OUT[f"C.sha.{name}"] = dict(sha256=h, matches_registered=ok, match=mode)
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
    # W. batch 11 invasion tests (exploratory)
    import tempfile
    for d in sorted(os.listdir(os.path.join(H, "runs", "b11"))):
        p = os.path.join(H, "runs", "b11", d, "invasion.json")
        if not os.path.isfile(p):
            continue
        shipped = json.load(open(p))
        OUT[f"W.{d}"] = shipped["summary"]
        if "--rerun-b11" in sys.argv:
            c = json.load(open(os.path.join(H, "runs", "b11", d, "config.json")))
            with tempfile.TemporaryDirectory() as t:
                run(["analysis/b11_invasion.py", "--env", c["env"], "--s", str(c["s"]), "--gper", "20", "--outdir", t]
                    + (["--rule", "own"] if d.startswith("b11own") else []))
                OUT[f"W.{d}.rerun_numbers_identical"] = b11_numbers(json.load(open(os.path.join(t, "invasion.json")))) == b11_numbers(shipped)
    # Y. batch 12 (RG confirmatory; GC exploratory after its manipulation gate failed, prereg/b12_deviations.md)
    OUT["Y.mancheck"] = mancheck("../prereg/mancheck_b12.json")
    run(["b12_score.py"])
    flat("Y", json.load(open(os.path.join(H, "runs", "b12_score.json"))))
    run(["analysis/b12_gc_explore.py"])
    flat("Y.gc_explore", json.load(open(os.path.join(H, "runs", "b12_gc_explore.json"))))
    for arm in ("GCg", "GCfixg"):  # instrumented re-run of _b4g56 (about 1 min each)
        r = run(["analysis/b12_clipcheck.py", arm, "_b4g56"], capture=True)
        OUT[f"Y.clipcheck.{arm}"] = json.loads(r.stdout.strip().splitlines()[-1])
    # Z. batch 13 (gate failed -> exploratory)
    OUT["Z.mancheck"] = mancheck("../prereg/mancheck_b13.json")
    run(["b13_score.py"])
    flat("Z", json.load(open(os.path.join(H, "runs", "b13_score.json"))))
    # AA. batch 14
    OUT["AA.mancheck"] = mancheck("../prereg/mancheck_b14.json")
    run(["b14_score.py"])
    flat("AA", json.load(open(os.path.join(H, "runs", "b14_score.json"))))
    # AB. batch 17 (frozen scorer crashes on the registered undefined state: deviation D1, b17_score_d1.py)
    OUT["AB.mancheck"] = mancheck("../prereg/mancheck_b17.json")
    OUT["AB.frozen_scorer_rc"] = run(["b17_score.py"], check=False).returncode
    run(["b17_score_d1.py"])
    flat("AB", json.load(open(os.path.join(H, "runs", "b17_score.json"))))
    # AC. batch 17r
    OUT["AC.mancheck"] = mancheck("../prereg/mancheck_b17r.json")
    run(["b17r_score.py"])
    flat("AC", json.load(open(os.path.join(H, "runs", "b17r_score.json"))))
    # AD. batch 18 and its cue analysis
    OUT["AD.mancheck"] = mancheck("../prereg/mancheck_b18.json")
    run(["b18_score.py"])
    flat("AD", json.load(open(os.path.join(H, "runs", "b18_score.json"))))
    run(["b18_cues_score.py"])
    flat("AD.cues", json.load(open(os.path.join(H, "runs", "b18_cues.json"))))
    # AE. batch 15 calibration (exploratory)
    for line in open(os.path.join(H, "runs", "b15inv_msi.out")):
        d = json.loads(line); name = d["runs"].split("e4l_cal_")[1].rstrip("_*")
        OUT[f"AE.A.{name}.{d['rule']}.s{d['s']}"] = num_summary(line)
    for line in open(os.path.join(H, "runs", "b15invA2_msi.out")):
        w = json.loads(line); d = json.loads(w["line"]); name = d["runs"].split("e4l_cal_")[1].rstrip("_*")
        OUT[f"AE.A2.{name}.g{w['gen']}.{d['rule']}.s{d['s']}"] = num_summary(w["line"])
    import csv as _csv
    import glob as _glob
    import numpy as _np
    for name in ("A2p10s05", "A2p10s10", "A2p20s05", "A2p20s10"):
        for lab, g0, g1 in (("early", 0, 9), ("late", 90, 99)):
            rows = []
            for f in sorted(_glob.glob(os.path.join(H, "runs", "j2live", f"e4l_cal_{name}_0", "_b4g*", "log.csv"))):
                r = [x for x in _csv.DictReader(open(f)) if g0 <= int(x["gen"]) <= g1]
                rows.append({k: float(_np.nanmean([float(x[k]) for x in r])) for k in ("para_gap", "para_gap_nk", "fit_res")})
            OUT[f"AE.A2traj.{name}.{lab}"] = {k: float(_np.mean([x[k] for x in rows])) for k in rows[0]}
    # AG. version 2 exploratory post-scoring numbers (after red-team review v2-1); needs the cue raw files from AD
    run(["analysis/p7v2_extra.py"])
    for k, v in json.load(open(os.path.join(H, "runs", "p7v2_extra.json"))).items():
        OUT["AG." + k] = v
    # AF. batch 12x cross-class byte identity
    same = tot = 0
    for d in sorted(_glob.glob(os.path.join(H, "runs", "j2live", "e4i_GC*_msi"))):
        for f in ("log.csv", "test.csv", "test_summary.csv"):
            tot += 1
            same += open(os.path.join(d, f), "rb").read() == open(os.path.join(d[:-4], f), "rb").read()
    OUT["AF.files_identical"] = dict(identical=same, of=tot)
    jd = os.path.join(H, "runs", "j2live")
    OUT["C.jobs"] = dict(e3b=sum(d.startswith("e3b") for d in os.listdir(jd)), e3c=sum(d.startswith("e3c") for d in os.listdir(jd)), e4g=sum(d.startswith("e4g") for d in os.listdir(jd)), e4h=sum(d.startswith("e4h") for d in os.listdir(jd)), e4i=sum(d.startswith("e4i") for d in os.listdir(jd)), e4j=sum(d.startswith("e4j") for d in os.listdir(jd)),
                       e4k=sum(d.startswith("e4k") for d in os.listdir(jd)), e4l=sum(d.startswith("e4l") for d in os.listdir(jd)),
                       e4m=sum(d.startswith("e4m") for d in os.listdir(jd)), e4n=sum(d.startswith("e4n") for d in os.listdir(jd)))
    json.dump(OUT, open(os.path.join(H, "numbers.json"), "w"), indent=1, default=float)
    for k, v in OUT.items():
        print(k, json.dumps(v, default=float))


if __name__ == "__main__":
    main()
