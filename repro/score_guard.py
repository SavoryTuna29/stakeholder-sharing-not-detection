"""Readout guard for preregistered scorers (designs/b1_deviations.md D1).
A scorer calls require(data, arms, key) for every readout a prediction uses. It stops with an error if any finished,
non-extinct run lacks the readout or has it as NaN, so a missing log column can never score as a silent NaN."""
import math


class MissingReadout(RuntimeError):
    pass


def require(d, arms, key):
    bad = []
    for a in arms:
        for t, v in d.cell(a).items():
            if v is None or v.get("extinct"):
                continue
            x = v.get(key)
            if x is None or (isinstance(x, float) and math.isnan(x)):
                bad.append(a + t)
    if bad:
        raise MissingReadout(f"readout '{key}' missing in {len(bad)} run(s), e.g. {bad[:4]}")
