"""Tests for e4h_sim.py (batch 7: partner-fixed shuffled gossip). Run: python test_e4h.py"""
import numpy as np

import e4h_sim as S


def _setup(seed=0):
    rng = np.random.default_rng(seed)
    members, grp = S.make_groups(rng, 50, 10)
    return rng, members, grp


def test_fixed_target_excludes_focal_and_partner_and_stays_in_group():
    rng, members, grp = _setup()
    P = S.make_perm(np.random.default_rng(7), members, 50)
    for m in members:
        for a in m:
            for b in m:
                if a != b:
                    assert P[a, b] != a and P[a, b] != b and grp[P[a, b]] == grp[a]


def test_mode3_target_fixed_within_generation():
    rng, members, grp = _setup()
    S.SHUF_RNG = np.random.default_rng(3)
    S._FIXP = S.make_perm(S.SHUF_RNG, members, 50)
    A = np.array([members[0][0]] * 3); B = np.array([members[0][1]] * 3)
    assert len(set(S._FIXP[A, B])) == 1


def test_mode3_main_stream_unchanged():
    rng, members, grp = _setup()
    rec = S.new_rec(50)
    rec["gp"][:] = np.random.default_rng(1).random((50, 50))
    A = np.arange(50)
    B = np.array([[k for k in members[grp[a]] if k != a][0] for a in A])
    old = S.GOSSIP_MODE
    try:
        S.SHUF_RNG = np.random.default_rng(9); S._FIXP = S.make_perm(S.SHUF_RNG, members, 50)
        S.GOSSIP_MODE = 3
        r3 = np.random.default_rng(5); S.pub_rep(rec, A, B, members, grp, r3)
        S.GOSSIP_MODE = 0
        r0 = np.random.default_rng(5); S.pub_rep(rec, A, B, members, grp, r0)
    finally:
        S.GOSSIP_MODE = old
    assert r3.random() == r0.random()


def test_mode3_village_main_stream_matches_mode0_until_behaviour_differs():
    """With gossip weight zero in every genome, the policy cannot see rep, so mode 3 and mode 0 runs are identical."""
    rng = np.random.default_rng(2)
    G = S.random_genomes(rng, 50)
    W1 = G[:, :S.NF * S.H].reshape(-1, S.NF, S.H); W1[:, 4, :] = 0.0  # no weight on the rep input
    G[:, :S.NF * S.H] = W1.reshape(50, -1)
    outs = []
    for mode in (0, 3):
        S.GOSSIP_MODE = mode; S.SHUF_RNG = np.random.default_rng(11)
        f, o = S.village(G, np.random.default_rng(4))
        outs.append((f, o["refuse"]))
    S.GOSSIP_MODE = 0
    assert np.array_equal(outs[0][0], outs[1][0]) and outs[0][1] == outs[1][1]


if __name__ == "__main__":
    n = 0
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(); n += 1; print("PASS", name)
    print(n, "passed")
