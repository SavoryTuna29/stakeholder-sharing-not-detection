"""Batch 12 EXPLORATORY (b12_deviations A3): GC contrasts with and without _b4g56, using the frozen scorer's
load() and paired() unchanged (same bootstrap seed 12345, fresh rng per variant). Writes runs/b12_gc_explore.json."""
import json, os
import numpy as np
import sys

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")  # repo copy: run from repro/
sys.path.insert(0, HERE)
import b12_score as S
c = S.load(os.path.join(HERE, "runs", "j2live"))
out = {}
for label, drop in (("all_60", []), ("without__b4g56", ["_b4g56"])):
    for arm in ("GCg", "GCfixg", "GCinert"):
        for t in drop:
            c.c[arm][t] = None
    rng = np.random.default_rng(12345)
    out[label] = {"GCg-GCfixg": S.paired(c, "GCg", "GCfixg", rng), "GCg-GCinert": S.paired(c, "GCg", "GCinert", rng),
                  "GCfixg-GCinert": S.paired(c, "GCfixg", "GCinert", rng),
                  "cells": {a: float(np.mean(list(c.vals(a, "gr").values()))) for a in ("GCg", "GCfixg", "GCinert")}}
json.dump(out, open(os.path.join(HERE, "runs", "b12_gc_explore.json"), "w"), indent=1)
for k, v in out.items():
    print(k, json.dumps(v))
