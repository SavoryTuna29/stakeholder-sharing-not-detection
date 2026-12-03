"""Registered manipulation check (lead 12-02 after the batch 10 bug; designs/PREREG_CHECKLIST.md). Run on the smoke
runs before freezing AND on the scored runs before scoring. It can only invalidate a batch, never change a verdict.
A spec (JSON) lists:
  "fields": [{"arms": [...], "key": "sleep_lo", "value": 1}, ...]   every run of those arms must record key == value
      in its config.json (j2 runs: config["cfg"][key]; e3/e4 runs: config["consts"][key]);
  "differ": [["armA", "armB"], ...]   for every paired run (same path once the arm name is removed), the log.csv of armA must NOT be
      byte-identical to armB's;
  "runs": {"armA": ["dir1", ...], ...}  run-directory glob patterns per arm (leaf dirs holding config.json + log.csv).
  "max_identical_frac": 0.0 (or a 3rd element of a "differ" pair)   default strict; a tolerance is allowed only if registered (with the reason) before scoring.
      Identical pairs are always listed so each can be explained.
  "arm_tokens": {"arm": ["tok", ...]}   optional: substrings of the path that identify the arm (default [arm]).
  "exempt_low_trigger": {"col": "trig_frac", "min_mean": 0.001}   optional, only if the prereg registers the same
      exclusion: an identical pair whose first arm's log has mean col < min_mean is exempt (and listed).
Prints PASS or FAIL lines and exits 1 on any failure.
  python mancheck.py SPEC.json [--root runs/j2live]"""
import argparse
import glob
import json
import os
import sys


def cfg_value(d, key):
    c = json.load(open(os.path.join(d, "config.json")))
    for part in ("cfg", "consts"):
        if isinstance(c.get(part), dict) and key in c[part]:
            return True, c[part][key]
    return False, None


def pair_key(rel, spec, arm):
    for tok in spec.get("arm_tokens", {}).get(arm, [arm]):  # default: the arm name itself appears in the path
        rel = rel.replace(tok, "|ARM|")
    return rel


def low_trigger(d, col, min_mean):
    import csv
    v = [float(r[col]) for r in csv.DictReader(open(os.path.join(d, "log.csv")))]
    return bool(v) and sum(v) / len(v) < min_mean


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--root", default="runs/j2live")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    runs = {arm: sorted(sum((glob.glob(os.path.join(a.root, p)) for p in pats), [])) for arm, pats in spec["runs"].items()}
    ok = True
    for arm, ds in runs.items():
        if not ds:
            print("FAIL no runs found for", arm); ok = False
    for f in spec.get("fields", []):
        for arm in f["arms"]:
            bad = []
            for d in runs[arm]:
                has, v = cfg_value(d, f["key"])
                if not has or v != f["value"]:
                    bad.append((os.path.basename(d), v if has else "MISSING"))
            print(("PASS" if not bad else "FAIL"), f"field {f['key']} == {f['value']!r} in all {len(runs[arm])} {arm} runs",
                  "" if not bad else f"bad: {bad[:3]}")
            ok &= not bad
    for pair in spec.get("differ", []):
        x, y = pair[:2]
        kx = {pair_key(os.path.relpath(d, a.root), spec, x): d for d in runs[x]}  # pair by path, arm tokens removed
        ky = {pair_key(os.path.relpath(d, a.root), spec, y): d for d in runs[y]}
        pairs = [(kx[k], ky[k]) for k in sorted(set(kx) & set(ky))]
        same = [dx for dx, dy in pairs
                if open(os.path.join(dx, "log.csv"), "rb").read() == open(os.path.join(dy, "log.csv"), "rb").read()]
        ex = spec.get("exempt_low_trigger")  # registered in advance: {"col": "trig_frac", "min_mean": 1e-3}
        exempt = [d for d in same if ex and low_trigger(d, ex["col"], ex["min_mean"])]
        if exempt:
            print("  exempt (registered low-trigger units, excluded from scoring):", [os.path.relpath(d, a.root) for d in exempt])
        same = [d for d in same if d not in exempt]
        fail = [os.path.relpath(d, a.root) for d in same]
        n = len(pairs)
        tol = pair[2] if len(pair) > 2 else spec.get("max_identical_frac", 0.0)  # default strict; any tolerance must be registered with reasons
        good = n > 0 and len(same) <= tol * n
        print(("PASS" if good else "FAIL"), f"{x} vs {y}: {n} paired runs, byte-identical: {len(same)} (allowed {tol:.0%})",
              "" if not fail else f"identical: {fail[:5]}")
        ok &= good
    print("MANIPULATION CHECK", "PASSED" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
