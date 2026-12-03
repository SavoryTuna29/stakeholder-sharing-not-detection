"""Batch 2 deviation D1 (designs/b2_deviations.md): runs the FROZEN b2_score.py unchanged, except that the readout
guard accepts an undefined detect_gap_fam ('dgf') in runs whose village collapsed (alive_end 0 over the whole late
window: no encounters, so the gap is undefined rather than missing). Every other readout is still required.
Those runs drop out of the dgf readout only; they are listed in the output.
  python b2_score_d1.py   ->  runs/b2_score.json (all parts) + runs/b2_score_d1_excluded.json"""
import json
import math
import os
import sys

import b2_score as S
import score_guard

EXCL = []
_req = score_guard.require


def require(d, arms, key):
    if key != "dgf":
        return _req(d, arms, key)
    bad = []
    for a in arms:
        for t, v in d.cell(a).items():
            if v is None or v.get("extinct"):
                continue
            if math.isnan(v.get("dgf", math.nan)):
                if v.get("alive") == 0.0:
                    EXCL.append(a + t)  # collapsed village: undefined, excluded from the dgf readout only
                else:
                    bad.append(a + t)
    if bad:
        raise score_guard.MissingReadout(f"readout 'dgf' missing in {len(bad)} non-collapsed run(s), e.g. {bad[:4]}")


S.require = require
if __name__ == "__main__":
    sys.argv = [sys.argv[0]]
    S.main()
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(EXCL, open(os.path.join(here, "runs", "b2_score_d1_excluded.json"), "w"))
    print("dgf excluded (collapsed villages):", EXCL)
