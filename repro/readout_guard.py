"""Readout guard v2 (b2 deviation D1 fix). score_guard.py stays as it was: it is frozen in the b1/b2 hashes.
Every readout a prediction uses goes through require(). A run is in one of three states for a readout:
  present    a finite value;
  undefined  NaN for a reason the prereg names, i.e. `undefined(run_dict)` returns True (e.g. the village collapsed,
             so there were no encounters). These runs are excluded from that readout only, and are counted and listed;
  missing    anything else (absent key, NaN without a registered reason). This stops the scorer.
require() returns the list of undefined runs, so the scorer can report them next to the result."""
import math


class MissingReadout(RuntimeError):
    pass


def _isnan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def require(d, arms, key, undefined=None):
    """d.cell(arm) -> {tag: run dict or None (unfinished)}. Extinct runs (run["extinct"]) are skipped, as before."""
    bad, und = [], []
    for a in arms:
        for t, v in d.cell(a).items():
            if v is None or v.get("extinct"):
                continue
            if not _isnan(v.get(key)):
                continue
            if undefined is not None and undefined(v):
                und.append(a + t)
                v.pop(key, None)
            else:
                bad.append(a + t)
    if bad:
        raise MissingReadout(f"readout '{key}' missing in {len(bad)} run(s), e.g. {bad[:4]}")
    return und
