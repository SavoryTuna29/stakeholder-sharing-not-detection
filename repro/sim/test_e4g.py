"""Tests for e4g_sim.py (batch 4). python -m pytest -q test_e4g.py"""
import csv
import os
import subprocess
import sys

import numpy as np

import e4g_sim as S

HERE = os.path.dirname(os.path.abspath(__file__))


def _run(script, od, *extra):
    subprocess.run([sys.executable, os.path.join(HERE, script), "--world", "A", "--gens", "4", "--tag", "tz",
                    "--outdir", od, "--set", "PERSIST=1", *extra], check=True, capture_output=True)
    return list(csv.reader(open(os.path.join(od, "log.csv")))), open(os.path.join(od, "test.csv")).read()


def test_mode0_identical_to_e3c(tmp_path):
    a, ta = _run("e3c_sim.py", str(tmp_path / "c"))
    b, tb = _run("e4g_sim.py", str(tmp_path / "g"))
    k = len(a[0])
    assert b[0][:k] == a[0] and [r[:k] for r in b] == a
    assert ta == tb


def test_mode0_identical_to_e3c_link_cut(tmp_path):
    a, ta = _run("e3c_sim.py", str(tmp_path / "c"), "NODEATH=1", "INV_FREE=1")
    b, tb = _run("e4g_sim.py", str(tmp_path / "g"), "NODEATH=1", "INV_FREE=1")
    assert [r[:len(a[0])] for r in b] == a and ta == tb


def test_modes_run_and_readouts_defined(tmp_path):
    for m in ("1", "2"):
        b, _ = _run("e4g_sim.py", str(tmp_path / m), f"GOSSIP_MODE={m}", "GOSSIP_K=8", "GOSSIP_SD=0")
        h = b[0]
        for r in b[1:]:
            assert r[h.index("badrep_frac")] != "nan" and r[h.index("ref_cleanrep")] != "nan"


def _setup(seed=0):
    rng = np.random.default_rng(seed)
    members, grp = S.make_groups(rng, 50, 10)
    rec = S.new_rec(50)
    rec["gp"][:] = rng.random((50, 50)) * 2
    rec["gn"][:] = rng.random((50, 50)) * 2
    A = np.arange(50)
    B = np.array([m[(list(m).index(a) + 1) % 10] for a in A for m in [members[grp[a]]]])
    return rng, members, grp, rec, A, B


def test_other_mate_excludes_focal_and_partner():
    rng, members, grp, rec, A, B = _setup()
    S.SHUF_RNG = np.random.default_rng(1)
    for _ in range(50):
        C = S.other_mate(A, B, members, grp)
        assert (C != A).all() and (C != B).all() and (grp[C] == grp[A]).all()


def test_clean_complete_gossip_is_exact():
    rng, members, grp, rec, A, B = _setup()
    old = S.GOSSIP_K, S.GOSSIP_SD
    S.GOSSIP_K, S.GOSSIP_SD = 8, 0.0
    try:
        r = S.gossip(rec, A, B, members, grp, rng)
    finally:
        S.GOSSIP_K, S.GOSSIP_SD = old
    for i, (a, b) in enumerate(zip(A, B)):
        K = [k for k in members[grp[a]] if k not in (a, b)]
        d = np.mean([rec["gp"][k, b] - rec["gn"][k, b] for k in K])
        assert abs(r[i] - np.clip(np.tanh(d), -1, 1)) < 1e-12


def test_mode1_zero_and_same_draws():
    rng, members, grp, rec, A, B = _setup()
    old = S.GOSSIP_MODE
    try:
        S.GOSSIP_MODE = 1
        r1 = np.random.default_rng(5); out = S.pub_rep(rec, A, B, members, grp, r1)
        S.GOSSIP_MODE = 0
        r0 = np.random.default_rng(5); S.pub_rep(rec, A, B, members, grp, r0)
    finally:
        S.GOSSIP_MODE = old
    assert (out == 0).all() and r1.random() == r0.random()


def test_mode2_main_stream_unchanged():
    rng, members, grp, rec, A, B = _setup()
    old = S.GOSSIP_MODE
    S.SHUF_RNG = np.random.default_rng(9)
    try:
        S.GOSSIP_MODE = 2
        r2 = np.random.default_rng(5); S.pub_rep(rec, A, B, members, grp, r2)
        S.GOSSIP_MODE = 0
        r0 = np.random.default_rng(5); S.pub_rep(rec, A, B, members, grp, r0)
    finally:
        S.GOSSIP_MODE = old
    assert r2.random() == r0.random()
