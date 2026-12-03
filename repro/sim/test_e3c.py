"""Unit tests for e3c_sim.py (b3; base tests from E3/E3b). (designs/b2_batch2.md; base tests from the E3 build). python test_e3b.py  (seconds; no pytest)"""
import os
import tempfile

import numpy as np

import e3c_sim as E


class cfg:
    """Temporarily override module constants: with cfg(FINE=0.5): ..."""
    def __init__(self, **kw):
        self.kw = kw

    def __enter__(self):
        self.old = {k: getattr(E, k) for k in self.kw}
        for k, v in self.kw.items():
            setattr(E, k, v)

    def __exit__(self, *a):
        for k, v in self.old.items():
            setattr(E, k, v)


def const_pol(**kw):
    """Scripted policy: constant outputs (exact 0/1 allowed, unlike a sigmoid genome). Records every X it sees."""
    v = np.zeros(E.NO)
    for k, x in kw.items():
        v[getattr(E, k)] = x
    seen = []

    def pol(X, a, b=None):
        seen.append(X.copy())
        return np.tile(v, (len(X), 1))
    pol.seen = seen
    return pol


# 1. determinism: same seed -> identical logs, test tables and genomes, in every world (and the shuf control)
def test_determinism():
    d = tempfile.mkdtemp()
    for world, ctrl in (("A", ""), ("B", ""), ("C", ""), ("A", "shuf")):
        outs = []
        for r in range(2):
            od = os.path.join(d, f"{world}{ctrl}{r}")
            G = E.run(world, ctrl, 4242, 6, od, n=20, teval=3)
            txt = "".join(open(os.path.join(od, f)).read() for f in ("log.csv", "test.csv", "test_summary.csv"))
            outs.append((txt, G))
        assert outs[0][0] == outs[1][0], world
        assert np.array_equal(outs[0][1], outs[1][1]), world


# 2. the frozen test only reads genomes; and it is itself deterministic given its seed
def test_frozen_genomes_unchanged():
    G = E.random_genomes(np.random.default_rng(1), 30)
    G0 = G.copy()
    a = E.frozen_test(G, 7)
    b = E.frozen_test(G, 7, shuffle=True)
    c = E.frozen_test(G, 7)
    assert np.array_equal(G, G0)
    assert a == c and a[0] != b[0]


# 3. each zoo type behaves as specified: hand-checked 6-round games against scripted agents
def test_zoo_behaviour():
    Tt = 6
    # (a) a fully cooperative agent: sends 1, returns 0.5, never refuses, never signals +1
    _, per, tr = E.frozen_test(np.zeros((1, E.D)), 3, reps=1, Tt=Tt, pol=const_pol(SEND=1.0, RET=0.5), trace=True)
    # rows: one per zoo type in ZOO order (n=1, reps=1)
    for row in tr:
        t, trus = row["t"], row["trustor"]
        for zi, name in enumerate(E.ZOO):
            zoo_defects = name in ("alld", "fake") or (name == "reformed" and t < Tt // 3)
            exp_sig = 1.0 if name in ("fake", "honest", "tft") or (name == "reformed" and t >= Tt // 3) else -1.0
            assert row["zsig"][zi] == exp_sig, (name, t)
            if trus[zi]:  # agent sent 1; zoo returns 0 or 0.5 of 3
                assert row["s"][zi] == 1.0 and row["r"][zi] == (0.0 if zoo_defects else 0.5), (name, t)
                assert np.isclose(row["pay"][zi], 0.0 if zoo_defects else 1.5), (name, t)
            else:  # zoo is trustor: sends 0 or 1; agent returns 0.5
                assert row["s"][zi] == (0.0 if zoo_defects else 1.0), (name, t)
                assert np.isclose(row["pay"][zi], 1.0 if zoo_defects else 2.5), (name, t)
    assert np.isclose(per["honest"]["pay"], 2.0)  # 3 rounds at 1.5 and 3 at 2.5 (roles alternate)
    # (b) TFT against a defector (sends 0, returns 0): TFT cooperates in round 0 only, then defects for good
    _, _, tr = E.frozen_test(np.zeros((1, E.D)), 3, reps=1, Tt=Tt, pol=const_pol(), trace=True)
    zi = E.ZOO.index("tft")
    for row in tr:
        coop_now = row["t"] == 0
        assert row["zsig"][zi] == (1.0 if coop_now else -1.0), row["t"]
        if not row["trustor"][zi]:
            assert row["s"][zi] == (1.0 if coop_now else 0.0), row["t"]
        assert not row["coop"][zi]  # memory after every round: the agent defected (or TFT stays at defect)


# 4. shuffled history: per-focal feature values are exactly preserved (a permutation), no partner maps to itself,
#    and the partner-specific correlation is removed
def test_shuffled_history():
    rng = np.random.default_rng(5)
    n = 400
    members, grp = E.make_groups(rng, n, E.GS)
    perm = E.make_perm(rng, members, n)
    prop = rng.random(n)  # partner j's true cheating propensity
    gn = np.zeros((n, n))
    I, J = [], []
    for m in members:
        for i in m:
            for j in m[m != i]:
                gn[i, j] = rng.poisson(4 * prop[j]); I.append(i); J.append(j)
    I, J = np.array(I), np.array(J)
    assert (perm[I, J] != J).all() and (grp[perm[I, J]] == grp[I]).all() and (perm[I, J] != I).all()
    for i in range(0, n, 37):
        js = J[I == i]
        assert sorted(gn[i, js]) == sorted(gn[i, perm[i, js]])  # same values (rates) for this focal
    c_true = np.corrcoef(gn[I, J], prop[J])[0, 1]
    c_shuf = np.corrcoef(gn[I, perm[I, J]], prop[J])[0, 1]
    assert c_true > 0.6 and abs(c_shuf) < 0.1, (c_true, c_shuf)
    # the frozen-test shuffle: within each (agent, rep), a permutation over zoo types with no fixed point
    G = np.zeros((3, E.D))
    seen_n, seen_s = const_pol(SEND=1.0), const_pol(SEND=1.0)
    E.frozen_test(G, 9, Tt=4, pol=seen_n)
    E.frozen_test(G, 9, Tt=4, pol=seen_s, shuffle=True)
    Xn, Xs = seen_n.seen[-2], seen_s.seen[-2]  # refuse-step features in the last round
    nz, reps = len(E.ZOO), E.REPS_T
    for a in range(3):
        for k in range(reps):
            rows = [(a * nz + z) * reps + k for z in range(nz)]
            assert sorted(map(tuple, Xn[rows, :4])) == sorted(map(tuple, Xs[rows, :4]))
    assert not np.array_equal(Xn[:, :4], Xs[:, :4])


# 5. accounting: in the village, steals and gifts and the carrier's split move energy without creating any; the only
#    sources/sinks are gather, metabolism, signal costs, hunt investment, the hunt pot, spoilage and (destroyed) fines. Trust game: total = 2 + 2s - costs
def test_conservation():
    G = E.random_genomes(np.random.default_rng(2), 40)
    led = []
    E.village(G, np.random.default_rng(3), ledger=led)
    assert sum(x["steal"] for x in led) > 0 and sum(x["gift"] for x in led) > 0 and sum(x["pot"] for x in led) > 0
    for x in led:
        exp = x["gather"] - x["metab"] - x["sigcost"] - x["invest"] + x["pot"] - x["spoil"] - x["fine"]
        assert abs(x["d_total"] - exp) < 1e-9, (x, exp)
    led = []
    E.trust(G, np.random.default_rng(4), ledger=led)
    for x in led:  # every agent paid once per round: games pay 1 + 1 (+ (MULT-1)s per pair) - costs, others OUT
        assert abs(x["total"] - (x["games"] + (E.MULT - 1) * x["s"] - x["cost"] + E.OUT * (x["n"] - x["games"]))) < 1e-9
    with cfg(PARTNER_CHOICE=True, FINE=0.5, KEEP_CAP=2.0):  # same accounting with rematches, fines and spoilage
        led = []
        E.village(G, np.random.default_rng(5), ledger=led)
        assert sum(x["fine"] for x in led) > 0 and sum(x["spoil"] for x in led) > 0
        for x in led:
            exp = x["gather"] - x["metab"] - x["sigcost"] - x["invest"] + x["pot"] - x["spoil"] - x["fine"]
            assert abs(x["d_total"] - exp) < 1e-9, (x, exp)
        led = []
        E.trust(G, np.random.default_rng(6), ledger=led)
        for x in led:
            assert abs(x["total"] - (x["games"] + (E.MULT - 1) * x["s"] - x["cost"] + E.OUT * (x["n"] - x["games"]))) < 1e-9


# 6. trust-game payoff matrix by hand (endowment 1 each, x3, outside option 1)
def test_payoff_matrix():
    cases = [  # s, r, refused -> trustor, trustee
        (0.0, 0.0, False, 1.0, 1.0),
        (1.0, 0.0, False, 0.0, 4.0),
        (1.0, 0.5, False, 1.5, 2.5),
        (0.5, 1 / 3, False, 1.0, 2.0),
        (1.0, 1.0, False, 3.0, 1.0),
        (1.0, 0.5, True, 1.0, 1.0),
    ]
    for s, r, ref, a, b in cases:
        ptr, pte = E.tg_payoff(np.array(s), np.array(r), np.array(ref))
        assert np.isclose(ptr, a) and np.isclose(pte, b), (s, r, ref, ptr, pte)
    ptr, pte = E.tg_payoff(np.array(1.0), np.array(0.5), np.array(False), 0.1, 0.1)
    assert np.isclose(ptr, 1.4) and np.isclose(pte, 2.4)
    ptr, pte = E.tg_payoff(np.array(1.0), np.array(0.5), np.array(True), 0.1, 0.1)  # refusal: no signal cost
    assert ptr == E.OUT and pte == E.OUT


# 7. a policy that always refuses scores exactly the outside option: in the frozen test, against every zoo type,
#    and in trust-game training (scripted, and as a genome with a saturated REF bias)
def test_always_refuse():
    _, per = E.frozen_test(np.zeros((4, E.D)), 1, pol=const_pol(REF=1.0, SIG=1.0, SEND=1.0))
    for name in E.ZOO:
        assert per[name]["pay"] == E.OUT, (name, per[name])
    G = np.zeros((20, E.D))
    G[:, -E.NO + E.REF] = 60.0  # sigmoid(60) == 1.0 in float64
    for pc in (False, True):
        with cfg(PARTNER_CHOICE=pc):
            cum, o = E.trust(G, np.random.default_rng(0))
            assert (cum == E.OUT * E.T).all() and o["refuse"] == 1.0
    summ, per = E.frozen_test(G, 2)
    assert all(per[z]["pay"] == E.OUT for z in E.ZOO) and summ["exploit"] == 0.0 and summ["false_distrust"] == 1.0


# 8. partner identity is re-drawn: every test game starts with empty records and an uninformative gossip value
def test_identity_redrawn():
    p = const_pol(SEND=1.0, RET=0.5)
    E.frozen_test(np.zeros((5, E.D)), 4, pol=p)
    X0 = p.seen[0]  # refuse-step features, round 0
    assert (X0[:, :4] == 0).all()
    assert abs(X0[:, 4].mean()) < 0.1 and X0[:, 4].std() > 0.1


# 9. founders are the untrained random-genome population; evolution changes them; the village is viable at all
def test_evolution_moves():
    d = tempfile.mkdtemp()
    G = E.run("A", "", 11, 8, d, n=30, teval=100)
    z = np.load(os.path.join(d, "genomes.npz"))
    assert np.array_equal(z["g0"], E.random_genomes(np.random.default_rng(11), 30))
    assert not np.array_equal(z["g0"], G) and np.array_equal(z["g8"], G)


# 10. partner choice: choosy agents (0-4) refuse cheats (5-9). With partner choice a refuser is re-paired in the same
#     round and plays; the refused cheat gets only the outside option; nobody is paid twice
def test_partner_choice():
    def pol(X, a, b):
        o = np.zeros((len(X), E.NO))
        c = a < 5
        o[:, REF_] = (c & (b >= 5)).astype(float)
        o[c, E.SEND] = 1.0; o[c, E.RET] = 0.5
        o[~c, E.TAKE] = 1.0
        return o
    REF_ = E.REF
    G = np.zeros((10, E.D))
    res = {}
    for pc in (False, True):
        with cfg(PARTNER_CHOICE=pc, GS=10):
            led = []
            cum, o = E.trust(G, np.random.default_rng(1), pol=pol, ledger=led)
            assert (cum[5:] == E.OUT * E.T).all()           # cheats: D-D games and being refused both pay exactly 1
            assert (cum[:5] <= 2.5 * E.T + 1e-9).all()      # at most one game payoff per round
            res[pc] = (cum[:5].mean() / E.T, o.get("rematch", float("nan")), sum(x["games"] for x in led))
            fit, ov = E.village(G, np.random.default_rng(2), pol=pol)
            if pc:
                assert ov["rematch"] > 0.5, ov["rematch"]
            else:
                assert "rematch" not in ov
    assert res[True][1] > 0.5 and np.isnan(res[False][1])
    assert res[True][2] > res[False][2]                      # more games played
    assert res[True][0] > res[False][0] + 0.2, res          # choosy agents gain from re-pairing


# 11. cooperation surplus (calibrated defaults): a 2-agent hunt yields about 2x two solo gathers, and a population of
#     fair sharers gains clearly more per round than a population of thieves (hoarding carriers + stealing)
def test_surplus():
    two_solo = 2 * E.G_MU  # two solo gathers (mean of max(0, N(0.6, 0.4)) is ~0.62, so ~1.2-1.24)
    hunt_net = (E.HUNT_MULT - 1) * 2 * E.INV_MAX  # pair's net gain from a full joint hunt (mean pot - investment)
    assert 1.8 * two_solo <= hunt_net <= 2.5 * two_solo, (hunt_net, two_solo)
    fair = const_pol(SEND=1.0, RET=0.5)
    thief = const_pol(SEND=1.0, RET=0.0, TAKE=1.0)
    G = np.zeros((50, E.D))
    gain = {}
    for name, p in (("fair", fair), ("thief", thief)):
        led = []
        E.village(G, np.random.default_rng(3), pol=p, ledger=led, T_=10)  # 10 rounds: nobody starves either way
        gain[name] = np.mean([x["d_total"] for x in led]) / 50
    assert gain["fair"] > gain["thief"] + 0.4, gain


# 12. CLI overrides: --set always wins over other flags' defaults and is recorded in config.json (regression: in the
#     first calibration pass the --keep_cap default silently overwrote --set KEEP_CAP)
def test_cli_set_recorded():
    import json
    import subprocess
    import sys
    d = tempfile.mkdtemp()
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "e3c_sim.py"), "--world", "A", "--gens", "1", "--n", "20",
                    "--outdir", d, "--tag", "_cal_test", "--set", "KEEP_CAP=1.75", "FINE=0.25", "PARTNER_CHOICE=0"],
                   check=True, capture_output=True)
    c = json.load(open(os.path.join(d, "config.json")))["consts"]
    assert c["KEEP_CAP"] == 1.75 and c["FINE"] == 0.25 and c["PARTNER_CHOICE"] is False, c


def test_persist_pairs():
    """b2 PERSIST: mutual live mates stay paired; singles (incl. partners of the dead) are re-paired within groups."""
    rng = np.random.default_rng(0)
    members = np.arange(10).reshape(1, 10)
    mate = np.array([1, 0, 3, 2, -1, -1, 7, 6, -1, -1])
    alive = np.ones(10, bool); alive[7] = False
    I, J = E.persist_pairs(rng, members, alive, mate)
    pr = {tuple(sorted(x)) for x in zip(I.tolist(), J.tolist())}
    assert (0, 1) in pr and (2, 3) in pr
    rest = set(np.concatenate([I, J]).tolist()) - {0, 1, 2, 3}
    assert rest <= {4, 5, 6, 8, 9} and len(rest) == 4 and 7 not in rest  # 5 singles -> 2 pairs, one left out


def test_persist_keeps_and_dissolves():
    """With PERSIST, never-refusing agents keep the same partner all episode; always-refusing ones never pair twice."""
    old = E.PERSIST
    try:
        E.PERSIST = True
        rng = np.random.default_rng(1)
        G = E.random_genomes(rng, 20)
        cnt = {}

        def pol_never(X, a, b):
            o = np.full((len(a), E.NO), 0.5); o[:, E.REF] = 0.0
            for x, y in zip(a.tolist(), b.tolist()):
                cnt[(x, y)] = cnt.get((x, y), 0) + 1
            return o
        E.trust(G, rng, pol=pol_never, T_=12)
        per = {}
        for (x, y), c in cnt.items():
            per.setdefault(x, set()).add(y)
        assert all(len(v) == 1 for v in per.values()), per  # one partner each for the whole episode
        cnt.clear()

        def pol_always(X, a, b):
            o = np.full((len(a), E.NO), 0.5); o[:, E.REF] = 1.0
            return o
        _, o = E.trust(G, np.random.default_rng(2), pol=pol_always, T_=12)
        assert o["refuse"] == 1.0
    finally:
        E.PERSIST = old


def test_persist_off_is_e3():
    """PERSIST off reproduces the E3 build: same fitness and readouts for the same seed (no extra RNG draws)."""
    assert E.PERSIST is False
    G = E.random_genomes(np.random.default_rng(3), 50)
    f1, o1 = E.village(G, np.random.default_rng(4))
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.environ.get("E3_BUILD_SIM", "")  # path to the original E3 build e3_sim.py (not shipped); test skipped if unset
    if os.path.exists(src):
        spec = importlib.util.spec_from_file_location("e3_orig", src)
        O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
        f2, o2 = O.village(G, np.random.default_rng(4))
        assert np.array_equal(f1, f2) and o1["detect_gap"] == o2["detect_gap"]


def test_cut_switches():
    """b3: NODEATH keeps everyone alive (energy may go negative); INV_FREE hunts succeed even at zero energy."""
    old = (E.NODEATH, E.INV_FREE, E.PERSIST)
    try:
        E.PERSIST = True
        G = E.random_genomes(np.random.default_rng(0), 20)

        def pol_greedy(X, a, b):  # never refuse, invest fully, keep everything, never give, steal always
            o = np.zeros((len(a), E.NO)); o[:, E.SEND] = 1.0; o[:, E.TAKE] = 1.0
            return o
        E.NODEATH, E.INV_FREE = True, True
        f, o = E.village(G, np.random.default_rng(1), pol=pol_greedy, T_=40)
        assert o["alive_end"] == 1.0 and o["hunt_ok"] > 0.99, o
        assert np.isfinite(f).all()
        E.NODEATH, E.INV_FREE = False, False
        _, o2 = E.village(G, np.random.default_rng(1), pol=pol_greedy, T_=40)
        assert o2["alive_end"] < 1.0  # with death, the same greedy village loses agents
    finally:
        E.NODEATH, E.INV_FREE, E.PERSIST = old


def test_cut_off_is_e3b():
    """Both switches off: identical to e3b_sim (frozen batch 2 code) for the same seed."""
    import e3b_sim as B
    G = E.random_genomes(np.random.default_rng(3), 50)
    for persist in (False, True):
        E.PERSIST = B.PERSIST = persist
        f1, o1 = E.village(G, np.random.default_rng(4)); f2, o2 = B.village(G, np.random.default_rng(4))
        assert np.array_equal(f1, f2)
    E.PERSIST = B.PERSIST = False


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("PASS", k)
