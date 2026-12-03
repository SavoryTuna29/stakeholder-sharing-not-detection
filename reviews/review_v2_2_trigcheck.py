"""Batch 13 trigger rates (trig_frac, mean over gens) per arm: median/IQR over units. Usage: python trigcheck.py repo"""
import csv, glob, os, sys
import numpy as np
J = os.path.join(sys.argv[1], "repro", "runs", "j2live")
for arm in ("GCg", "GCfixg"):
    v = []
    for d in glob.glob(os.path.join(J, f"e4j_{arm}_b13r?_GC?")):
        L = {}
        for r in csv.DictReader(open(os.path.join(d, "log.csv"))):
            L.setdefault(r["tag"], []).append(float(r["trig_frac"]))
        v += [np.nanmean(x) for x in L.values()]
    v = np.array(v)
    print(arm, "units", len(v), "median %.4f IQR %.4f-%.4f" % tuple(np.percentile(v, [50, 25, 75])), "max %.4f" % v.max(), "share<0.01: %.2f" % (v < 0.01).mean())
