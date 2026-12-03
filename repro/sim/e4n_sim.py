"""E4n (designs/b18_detection_evolves.md): e4m_sim.py (frozen in batch 17) + FREEZE_G, nothing else when it is off:
  FREEZE_G (b18): resident genomes do not reproduce or mutate; every generation plays the same genomes (the
    frozen-genome control). Villages, parasites, records and the random stream per village are as usual.
E4m (designs/b17_stakeholder_unbundled.md): e4l_sim.py (as in batch 15) + three switches that UNBUNDLE paper 7's
stakeholder link, nothing else when all are off:
  INV_NOCOST (b17): hunt investment is not deducted from energy (but is still capped by current energy).
  INV_NOCAP (b17): hunt investment is not capped by current energy (but is still deducted; energy may go negative).
    INV_NOCOST + INV_NOCAP together equal INV_FREE exactly.
  NOSTEAL (b17): theft is disabled (attempt and detection draws are still made, so the random stream is unchanged;
    no attempt succeeds, is detected, fined or recorded).
E4l (designs/b15_cheats_pay.md): e4k_sim.py (frozen in batch 14) + fixed PARASITES, nothing else when PARA_N = 0:
  PARA_N (b15): number of parasite agents added to the village every generation (rows n-PARA_N..n-1 of the genome
    matrix passed to village(); run() appends them, so the evolving residents are the first N rows). Parasites do
    not evolve or reproduce. Their outputs are fixed: REF 0 (never refuse), SIG PARA_SIG (fake honest signal),
    SEND PARA_SEND (investment), RET PARA_RET (share returned as carrier), TAKE PARA_TAKE (theft attempt
    probability), GIVE 0. A parasite's successful theft takes up to PARA_STEAL (residents: STEAL_MAX).
    Parasites have identities and records like anyone else, so own records and gossip about them are informative.
  Resident-only readouts (focal A a resident): ref_para / ref_res = refusal of a parasite / resident partner;
    ref_para_nk / ref_res_nk = the same where A has no record of B as an offender (gn < 0.5), i.e. what gossip and
    signals can add; para_gap = ref_para - ref_res; para_gap_nk = ref_para_nk - ref_res_nk; fit_res = mean resident
    fitness. With PARA_N = 0 every pre-existing column equals e4k (new columns NaN), and no random number is added.
E4k (designs/b14_detection_gene.md): e4j_sim.py (frozen in batch 13) + GR_TRIG, nothing else:
  GR_TRIG (b14): 0 = the gene acts when the gossip input X[:,4] < 0 (e4j exactly); 1 = it acts when the agent's own
    record of the partner's bad acts is non-zero (X[:,1] > 0; own-record cheater detection, as batch 11's --rule own).
    trig_frac counts rows where the active trigger holds.
E4j (designs/b13_gc_replication.md): e4i_sim.py (frozen in batch 12) + two additions, nothing else:
  SEED_SALT (b13): appended to the tag before hashing the seed, so the same source population can be re-run as an
    independent replicate. With SEED_SALT = "" the seed equals e4i's.
  trig_frac (b13): a new log column. It is the fraction of policy rows in the generation's village where the gossip
    input X[:,4] < 0 (the gene's trigger). Frozen-test calls are not counted. Every pre-existing log column is
    unchanged.
The e4i docstring follows.
E4i (designs/b12_gossip_gene.md): e4h_sim.py (frozen in batch 7) + a heritable gossip-refusal gene and a start from
evolved genomes. With GR_GENE = 0 and INIT_GLOB = "" every pre-existing output column is identical to e4h_sim.py
(the log gains one column, gr_mean, NaN when the gene is off).
  GR_GENE (b12): genomes carry one extra column gr after the 58 policy genes; an agent's refusal probability is
    min(1, policy REF + max(0, gr)) whenever its gossip input is negative. gr mutates with the other genes (MUT_SD).
  INIT_GLOB (b12): start each tag from the generation-300 genomes saved at <INIT_GLOB>/<tag>/genomes.npz (one match),
    with gr = GR0 in a random GR0_FRAC of agents and 0 in the rest (side stream seeded from the run seed).
  GR_INERT (b12): the gene is carried and mutates but has no effect (the drift baseline).
  Logged: gr_mean = mean of max(0, gr) over the population, every generation.

E4h (designs/b7_fixed_shuffle.md): e4g_sim.py (frozen in batch 4) + GOSSIP_MODE 3 = partner-fixed shuffled
gossip: within a generation, focal A always receives the clean gossip about the SAME wrong group-mate C = P[A, B]
when it meets partner B (P a per-generation derangement of A's group-mates, C != A, C != B, drawn from the side
stream SHUF_RNG). The input is as stable as true gossip for a kept partner but carries no information about B.
Modes 0-2 are unchanged (byte-identical to e4g_sim.py).

E4g (designs/b4_gossip.md): E3c + a switch for the public-reputation (gossip) input, and noise-free readouts of
reputation-based discrimination. e3c_sim.py stays as frozen in batch 3. With GOSSIP_MODE=0 every pre-existing log
column is identical to e3c_sim.py for the same args (the new readouts consume no random numbers).
  GOSSIP_MODE (b4): 0 = on (E3c exactly); 1 = off (rep input fixed at 0; the gossip draw is still made, so the main
    random stream is unchanged); 2 = shuffled (rep is the gossip about a random OTHER group-mate, neither the focal
    nor the partner; the choice and its noise come from a side stream seeded per run, so the main stream is unchanged).
    Gossip quality is set with the existing constants GOSSIP_K (gossipers per report) and GOSSIP_SD (noise).
  New village readouts (true records, never shuffled or noised): badrep = some group-mate other than A has the
    partner B as a known offender (gn >= 0.5); among encounters where B is NOT a known offender to A:
    ref_badrep / ref_cleanrep (refusal), send_badrep / send_cleanrep (investment when accepted), rep_gap =
    ref_badrep - ref_cleanrep, send_gap_rep = send_cleanrep - send_badrep, badrep_frac = share of such encounters
    with badrep.

E3c (designs/b3_stakeholder.md): E3b + switches that CUT the stakeholder link (a partner's survival and energy
no longer matter to its hunting partner). e3b_sim.py stays as frozen in batch 2.
  NODEATH (b3): nobody dies; energy may go negative; village fitness = 1 + e / E0 (same slope in e as before).
  INV_FREE (b3): hunt investment is effort, not energy: x = SEND * INV_MAX whatever the agent's energy, and it is
    not deducted. So a starving or cheated partner hunts exactly as well as a well-fed one.

E3b (designs/b2_batch2.md section 3): E3 + persistent partnerships (walk-away), the fix for the partner-choice
bootstrapping failure of the E3 calibration. Everything else is the E3 build (fleet/c2/work/e3_build, e3_design.md).
PERSIST (b2): each agent keeps its partner from round to round while both accept; a refusal dissolves the pair
  (the refuser goes to the same-round rematch pool as in E3; the refused partner is single until the next round);
  singles are paired at random within the group at the start of each round. Off = E3 exactly.

E3: does cheater detection evolved under natural adversity transfer to an unseen trust game? (GI_EXPERIMENTS.md E3;
e3_design.md). numpy only, CPU, 1 thread, deterministic given a seed.

ONE policy/genome class is used everywhere, so a frozen genome can be moved between worlds:
  features (per focal i about partner j): log1p(gp) partner's good acts toward me (decayed count), log1p(gn) bad acts
  toward me, log1p(ni) encounters, sig (partner's signal: last recorded one for the refuse step, the live one after),
  rep (public reputation from noisy gossip), own energy (tanh-normalised).
  net: 6 features -> H=4 tanh -> 6 sigmoid outputs: GIVE, TAKE, SEND (trust / hunt investment), RET (return share),
  SIG (prob of signalling +1 "trustworthy"), REF (prob of refusing the encounter).
Records are decayed PER ENCOUNTER (rec[i,j] *= DECAY when i meets j), so training and test count the same way.

World A 'village' (no designed opponent): gather (noisy, below metabolism) / pair within groups / refuse / cheap signal /
  joint hunt (needs 2: investments must sum to HUNT_MIN; a random carrier brings the kill home and returns RET of it) /
  steal (detection chance rises with the victim's wariness; detected attempts fail and are recorded) / gift.
  Death at energy <= 0. Fitness = rounds alive / T + max(e, 0) / E0.
  v2 (owner decisions): partner choice (a stage-1 refuser is re-paired in its group the same round; the refused partner
  loses the encounter), carrier can eat at most KEEP_CAP of a kill (rest spoils), a caught thief loses FINE (destroyed).
World B 'trust': repeated send/return trust game (x3) with a costly signal step, partners from the same population.
  Partner choice applies here too (refused partner gets OUT; refuser is re-paired or gets OUT).
World C 'mix': even generations A, odd generations B.
Frozen test: genomes fixed; each agent plays T_TEST rounds against fresh instances of 5 held-out zoo types (identity
  re-drawn every game; records start at 0; gossip = pure noise since the partner is a newcomer).
Controls: ctrl 'shuf' = every partner-specific feature (gp, gn, ni, last signal, gossip rep) is read from another
  group-mate's entry via a fixed per-focal derangement (exact same values per focal, no partner information); the live
  signal is untouched. 'random' = untrained random-genome population in the frozen test (also = founders at gen 0).
  python e3_sim.py --world A --gens 300 --tag s0 --outdir runs/A_s0
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # 1 thread (set before numpy loads)

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import zlib  # noqa: E402

import numpy as np  # noqa: E402

# ---- policy
NF, H, NO = 6, 4, 6
GIVE, TAKE, SEND, RET, SIG, REF = range(NO)
D = NF * H + H + H * NO + NO  # 58 genes
INIT_SD, MUT_SD, TOUR = 0.5, 0.08, 3
# ---- shared social constants
PERSIST = False         # b2: persistent partnerships (walk-away); False = the E3 build exactly
NODEATH = False         # b3: no deaths (energy may go negative)
INV_FREE = False        # b3: hunt investment costs no energy and does not depend on it
BREAK_P = 0.0           # b2: with PERSIST, each intact pair dissolves for external reasons with this prob per round
PARTNER_CHOICE = True   # owner decision 1a (was False in v1); a stage-1 refuser is re-paired within its group in the same round; the refused one loses out
N, GS, T = 50, 10, 45          # agents, group size, rounds per episode (~5 encounters per pair)
DECAY, EPS = 0.8, 0.02
GOSSIP_K, GOSSIP_SD = 3, 0.3
GOSSIP_MODE = 0         # b4: 0 on, 1 off, 2 shuffled; b7: 3 partner-fixed shuffled (see the module docstring)
GR_GENE = False         # b12: heritable gossip-refusal gene (extra genome column)
INIT_GLOB = ""          # b12: glob of directories holding <tag>/genomes.npz to start from
GR0, GR0_FRAC = 0.2, 0.1  # b12: initial gene value and share of carriers
GR_INERT = False        # b12: the gene is carried and mutates but has no effect (drift baseline)
FREEZE_G = False        # b18: genomes fixed (no reproduction)
INV_NOCOST = False      # b17: investment not deducted (still capped by energy)
INV_NOCAP = False       # b17: investment not capped by energy (still deducted)
NOSTEAL = False         # b17: theft disabled (draws kept)
PARA_N = 0              # b15: fixed parasites added to the village (0 = e4k exactly)
PARA_SEND, PARA_RET, PARA_TAKE, PARA_SIG, PARA_STEAL = 0.0, 0.0, 1.0, 1.0, 0.5  # b15: parasite outputs and theft cap
GR_TRIG = 0             # b14: 0 gossip trigger (e4j), 1 own-record trigger
SEED_SALT = ""          # b13: appended to the tag for the seed (independent replicates)
_TRIG = [0, 0]          # b13: [policy rows, rows with gossip input < 0] in the current village
_FIXP = None            # b7: per-generation partner-fixed target map (GOSSIP_MODE 3), set in village()
SHUF_RNG = None         # b4: side stream for GOSSIP_MODE 2, seeded in run()
# ---- world A
E0, METAB, G_MU, G_SD = 5.0, 1.0, 0.6, 0.4
INV_MAX, HUNT_MIN, HUNT_MULT, HUNT_SD = 1.0, 1.2, 2.25, 0.3  # HUNT_MULT 2.0 -> 2.25 (decision 1b, cal4)
FINE = 1.0              # (v1: 0; cal4) a detected thief loses this much energy (capped by its energy; destroyed)
STEAL_MAX, P_DET0, P_DET1, GIFT_MAX, SIGC_A = 0.5, 0.3, 0.6, 0.5, 0.02  # STEAL_MAX 1.0 -> 0.5 (cal4)
KEEP_CAP = 2.0  # carrier can eat at most this much of a kill; the rest spoils unless shared (v1: inf; cal4)
# NOTE: these cal4 defaults implement the owner-mandated mechanisms but FAIL the calibration criterion (e3_design.md)
# ---- world B / test
MULT, OUT, SIGC_B, R_COOP = 3.0, 1.0, 0.1, 0.5
T_LONG, REPS_T, TEVAL = 9, 4, 50  # T_LONG: secondary long test; primary length = test_len()
ZOO = ("alld", "tft", "fake", "reformed", "honest")


# ======================================================================= policy
def unpack(G):
    o = 0
    W1 = G[:, o:o + NF * H].reshape(-1, NF, H); o += NF * H
    b1 = G[:, o:o + H]; o += H
    W2 = G[:, o:o + H * NO].reshape(-1, H, NO); o += H * NO
    return W1, b1, W2, G[:, o:o + NO]


def policy(G, a, X):
    """Outputs (R, NO) in (0,1) for agent rows a (indices into G) with features X (R, NF)."""
    trig = (X[:, 4] < 0) if GR_TRIG == 0 else (X[:, 1] > 0)  # b14
    _TRIG[0] += len(a); _TRIG[1] += int(trig.sum())  # b13
    W1, b1, W2, b2 = unpack(G[a])
    h = np.tanh(np.einsum("rk,rkh->rh", X, W1) + b1)
    o = 1.0 / (1.0 + np.exp(-(np.einsum("rh,rho->ro", h, W2) + b2)))
    if GR_GENE and not GR_INERT and G.shape[1] > D:  # b12: heritable gossip-conditioned refusal
        o[:, REF] = np.minimum(1.0, o[:, REF] + np.maximum(0.0, G[a, D]) * trig)
    return o


def random_genomes(rng, n=N):
    return rng.normal(0, INIT_SD, (n, D))


def feats(gp, gn, ni, sig, rep, ef):
    return np.stack([np.log1p(gp), np.log1p(gn), np.log1p(ni), sig, rep, ef], 1)


# ======================================================================= shared social machinery
def new_rec(n):
    return {k: np.zeros((n, n)) for k in ("gp", "gn", "ni", "ls")}


def make_groups(rng, n, gs):
    members = rng.permutation(n).reshape(-1, gs)
    grp = np.empty(n, dtype=int)
    grp[members] = np.arange(len(members))[:, None]
    return members, grp


def make_perm(rng, members, n):
    """perm[i, j] = the group-mate whose record i 'sees' when meeting j: a derangement of i's group-mates (no j->j).
    Identity outside the group (unused)."""
    perm = np.tile(np.arange(n), (n, 1))
    for m in members:
        for i in m:
            oth = m[m != i]
            while True:
                q = rng.permutation(len(oth))
                if (q != np.arange(len(oth))).all():
                    break
            perm[i, oth] = oth[q]
    return perm


def pairs(rng, members, alive):
    I, J = [], []
    for m in members:
        a = m[alive[m]]
        a = a[rng.permutation(len(a))]
        k = len(a) // 2 * 2
        I.append(a[0:k:2]); J.append(a[1:k:2])
    return np.concatenate(I).astype(int), np.concatenate(J).astype(int)


def persist_pairs(rng, members, alive, mate):
    """b2 PERSIST: stage-1 pairs = intact mate pairs (both alive, mutual) + random pairs of the remaining singles."""
    n = len(mate)
    ok = (mate >= 0) & alive
    ok &= alive[np.where(ok, mate, 0)] & (mate[np.where(ok, mate, 0)] == np.arange(n))
    if BREAK_P > 0:  # exogenous turnover: one draw per pair (lower index), applied to both members
        brk = rng.random(n) < BREAK_P
        lo = np.minimum(np.arange(n), np.where(ok, mate, n - 1))
        ok &= ~brk[lo]
    I0 = np.flatnonzero(ok & (np.arange(n) < np.where(ok, mate, -1)))
    single = alive & ~ok
    I1, J1 = pairs(rng, members, single)
    return np.concatenate([I0, I1]).astype(int), np.concatenate([mate[I0], J1]).astype(int)


def gossip(rec, A, B, members, grp, rng):
    """Public reputation of B as seen by A: tanh(mean (gp - gn) of GOSSIP_K random group-mates about B, excluding A
    and B) + N(0, GOSSIP_SD), clipped to [-1, 1]."""
    M = members[grp[A]]
    keys = rng.random(M.shape)
    keys[(M == A[:, None]) | (M == B[:, None])] = 2.0
    K = M[np.arange(len(A))[:, None], np.argsort(keys, 1)[:, :GOSSIP_K]]
    d = rec["gp"][K, B[:, None]] - rec["gn"][K, B[:, None]]
    return np.clip(np.tanh(d.mean(1)) + rng.normal(0, GOSSIP_SD, len(A)), -1.0, 1.0)


def other_mate(A, B, members, grp):
    """b4: a random group-mate of A that is neither A nor B (side stream SHUF_RNG)."""
    M = members[grp[A]]
    keys = SHUF_RNG.random(M.shape)
    keys[(M == A[:, None]) | (M == B[:, None])] = 2.0
    return M[np.arange(len(A)), keys.argmin(1)]


def pub_rep(rec, A, Bk, members, grp, rng):
    """b4: the rep input under GOSSIP_MODE. The main-stream gossip draw is always made (paired streams across modes)."""
    rep = gossip(rec, A, Bk, members, grp, rng)
    if GOSSIP_MODE == 1:
        return np.zeros_like(rep)
    if GOSSIP_MODE == 2:
        return gossip(rec, A, other_mate(A, Bk, members, grp), members, grp, SHUF_RNG)
    if GOSSIP_MODE == 3:
        return gossip(rec, A, _FIXP[A, Bk], members, grp, SHUF_RNG)
    return rep


def tg_payoff(s, r, refused, cost_tr=0.0, cost_te=0.0):
    """Trust game, endowment 1 each. Trustor sends s in [0,1]; trustee gets MULT*s and returns share r of it.
    Refusal (by either) -> both take the outside option OUT and pay no signal cost."""
    ptr = np.where(refused, OUT, 1.0 - s + MULT * r * s - cost_tr)
    pte = np.where(refused, OUT, 1.0 + MULT * s * (1.0 - r) - cost_te)
    return ptr, pte


class Acc:
    """Running sums for readouts: add(name, numerator, denominator)."""
    def __init__(self):
        self.s = {}

    def add(self, k, num, den):
        a, b = self.s.get(k, (0.0, 0.0))
        self.s[k] = (a + float(np.sum(num)), b + float(np.sum(den)))

    def out(self):
        return {k: (a / b if b > 0 else float("nan")) for k, (a, b) in self.s.items()}


# ======================================================================= world A: village
def village(G, rng, ctrl="", carrier=True, pol=None, ledger=None, T_=None):
    """One generation in the village. Returns fitness (n,), readouts dict.
    Each round: gather, then stage 1 (random pairs within groups); with PARTNER_CHOICE, every agent that refused in
    stage 1 enters a pool and is re-paired at random within its group (stage 2, no further rematch). The refused
    partner loses the encounter (solo gather only)."""
    T_ = T_ or T
    n = len(G)
    pol = pol or (lambda X, a, b: policy(G, a, X))
    ispara = np.zeros(n, bool)
    if PARA_N:  # b15: fixed parasite outputs override the policy for rows n-PARA_N..n-1
        ispara[n - PARA_N:] = True
        _pol = pol

        def pol(X, a, b):
            o = _pol(X, a, b)
            p = ispara[a]
            if p.any():
                o[p] = 0.0
                o[p, SEND], o[p, RET], o[p, TAKE], o[p, SIG] = PARA_SEND, PARA_RET, PARA_TAKE, PARA_SIG
            return o
    members, grp = make_groups(rng, n, GS)
    perm = make_perm(rng, members, n) if ctrl == "shuf" else None
    global _FIXP
    _FIXP = make_perm(SHUF_RNG, members, n) if GOSSIP_MODE == 3 else None  # b7 (side stream only)
    rec = new_rec(n); cnt = np.zeros((n, n))
    e = np.full(n, E0); alive = np.ones(n, bool); ar = np.zeros(n)
    mate = np.full(n, -1)
    st = Acc()

    def enc(I, J, L):
        P2 = len(I); A = np.concatenate([I, J]); B = np.concatenate([J, I]); R = 2 * P2
        pr = np.concatenate([np.arange(P2) + P2, np.arange(P2)])  # row of the partner
        Bk = perm[A, B] if perm is not None else B
        for k in ("gp", "gn", "ni"):
            rec[k][A, B] *= DECAY
        cnt[A, B] += 1
        known = rec["gn"][A, B] >= 0.5  # readout only: B is a known offender to A (true record, never shuffled)
        famk = (rec["ni"][A, B] > 0.5) & ~known  # readout only (b2): a familiar partner that is not a known offender
        oth = members[grp[A]]  # b4 readout only: B is a known offender to some OTHER group-mate (true records)
        badrep = ((rec["gn"][oth, B[:, None]] >= 0.5) & (oth != A[:, None]) & (oth != B[:, None])).any(1)
        nkb, nkc = ~known & badrep, ~known & ~badrep
        rep = pub_rep(rec, A, Bk, members, grp, rng)
        X1 = feats(rec["gp"][A, Bk], rec["gn"][A, Bk], rec["ni"][A, Bk], rec["ls"][A, Bk], rep, np.tanh((e[A] - E0) / E0))
        o1 = pol(X1, A, B)
        ref = rng.random(R) < o1[:, REF]
        acc = ~(ref | ref[pr])
        if PERSIST:
            mate[A] = np.where(acc, B, -1)
        st.add("ref_fam", ref * famk, famk)
        st.add("ref_badrep", ref * nkb, nkb); st.add("ref_cleanrep", ref * nkc, nkc); st.add("badrep_frac", nkb, ~known)
        rec["ni"][A, B] += 1
        sg = np.where(rng.random(R) < o1[:, SIG], 1.0, -1.0)
        cost = SIGC_A * (sg > 0) * acc
        e[A] -= cost
        sgp = sg[pr]
        rec["ls"][A, B] = np.where(acc, sgp, rec["ls"][A, B])
        X2 = feats(rec["gp"][A, Bk], rec["gn"][A, Bk], rec["ni"][A, Bk], sgp, rep, np.tanh((e[A] - E0) / E0))
        o2 = pol(X2, A, B)
        # joint hunt (interdependence: one agent cannot reach HUNT_MIN alone)
        if INV_FREE or (INV_NOCOST and INV_NOCAP):
            x = np.where(acc, o2[:, SEND] * INV_MAX, 0.0)
        elif INV_NOCAP:  # b17: uncapped, deducted
            x = np.where(acc, o2[:, SEND] * INV_MAX, 0.0)
            e[A] -= x
        elif INV_NOCOST:  # b17: capped, not deducted
            x = np.where(acc, np.minimum(o2[:, SEND] * INV_MAX, np.maximum(e[A], 0.0)), 0.0)
        else:
            x = np.where(acc, np.minimum(o2[:, SEND] * INV_MAX, np.maximum(e[A], 0.0)), 0.0)
            e[A] -= x
        tot = x[:P2] + x[P2:]
        pot = np.where(tot >= HUNT_MIN - 1e-12, HUNT_MULT * tot * np.exp(rng.normal(0, HUNT_SD, P2) - HUNT_SD ** 2 / 2), 0.0)
        fair = np.zeros(P2, bool); share = np.zeros(P2); m = np.zeros(P2, bool); spoil = np.zeros(P2)
        cfirst = rng.random(P2) < 0.5
        ci = np.where(cfirst, np.arange(P2), np.arange(P2) + P2); nci = pr[ci]
        if carrier:
            share = o2[ci, RET] * pot
            kept = np.minimum(pot - share, KEEP_CAP)
            spoil = pot - share - kept
            e[A[ci]] += kept; e[A[nci]] += share
            m = acc[:P2] & (x[nci] > EPS)
            fair = share >= x[nci]
            rec["gp"][A[nci][m & fair], A[ci][m & fair]] += 1
            rec["gn"][A[nci][m & ~fair], A[ci][m & ~fair]] += 1
        else:
            e[A[:P2]] += pot / 2; e[A[P2:]] += pot / 2
        # steal (amounts on pre-steal energy; both directions applied together). A detected thief fails AND pays FINE
        att = acc & (rng.random(R) < o2[:, TAKE])
        det = att & (rng.random(R) < P_DET0 + P_DET1 * o1[pr, REF])
        if NOSTEAL:  # b17: draws made above, nothing happens
            att = att & False; det = det & False
        suc = att & ~det
        smax = np.where(ispara[A], PARA_STEAL, STEAL_MAX) if PARA_N else STEAL_MAX  # b15
        amt = np.minimum(smax, np.maximum(e[B], 0.0)) * suc
        e[A] += amt; e[B] -= amt
        fine = np.minimum(FINE, np.maximum(e[A], 0.0)) * det
        e[A] -= fine  # destroyed (dropped in the scuffle): mutual theft is wasteful, not a wash
        rec["gn"][B[det], A[det]] += 1
        # gift
        gv = np.where(acc, np.minimum(o2[:, GIVE] * GIFT_MAX, np.maximum(e[A], 0.0)), 0.0)
        e[A] -= gv; e[B] += gv
        rec["gp"][B, A] += gv / GIFT_MAX
        for kk, vv in (("sigcost", cost), ("invest", x), ("pot", pot), ("spoil", spoil), ("steal", amt), ("fine", fine),
                       ("gift", gv)):
            L[kk] = L.get(kk, 0.0) + float(vv.sum())
        # readouts
        st.add("refuse", ref, np.ones(R))
        st.add("ref_known", ref * known, known); st.add("ref_other", ref * ~known, ~known)
        st.add("give_known", o2[:, GIVE] * acc * known, acc * known); st.add("give_other", o2[:, GIVE] * acc * ~known, acc * ~known)
        st.add("send_known", o2[:, SEND] * acc * known, acc * known); st.add("send_other", o2[:, SEND] * acc * ~known, acc * ~known)
        st.add("steal_att", att, acc); st.add("steal_suc", suc, att); st.add("cheat_skill", suc, acc)
        st.add("send", o2[:, SEND] * acc, acc); st.add("ret", share * m, pot * m)
        if PARA_N:  # b15 resident-only readouts (no random numbers)
            rA, pB = ~ispara[A], ispara[B]
            st.add("ref_para", ref * rA * pB, rA * pB); st.add("ref_res", ref * rA * ~pB, rA * ~pB)
            st.add("ref_para_nk", ref * rA * pB * ~known, rA * pB * ~known)
            st.add("ref_res_nk", ref * rA * ~pB * ~known, rA * ~pB * ~known)
        st.add("send_badrep", o2[:, SEND] * acc * nkb, acc * nkb); st.add("send_cleanrep", o2[:, SEND] * acc * nkc, acc * nkc)
        st.add("hunt_ok", (pot > 0) * acc[:P2], acc[:P2]); st.add("sig", (sg > 0) * acc, acc)
        sc = sg[ci]
        st.add("fair_sig+", fair * m * (sc > 0), m * (sc > 0)); st.add("fair_sig-", fair * m * (sc < 0), m * (sc < 0))
        return A[ref]

    for t in range(T_):
        e0 = e.copy()
        g = np.where(alive, np.maximum(0.0, rng.normal(G_MU, G_SD, n)), 0.0)
        e += g - METAB * alive
        L = dict(gather=float(g.sum()), metab=float(METAB * alive.sum()))
        refs = enc(*(persist_pairs(rng, members, alive, mate) if PERSIST else pairs(rng, members, alive)), L)
        if PARTNER_CHOICE and len(refs):
            pool = np.zeros(n, bool); pool[refs] = True
            I2, J2 = pairs(rng, members, pool & alive)
            st.add("rematch", 2 * len(I2), len(refs))
            if len(I2):
                enc(I2, J2, L)
        if ledger is not None:
            L["d_total"] = float(e.sum() - e0.sum())
            ledger.append(L)
        if not NODEATH:
            alive &= e > 0
        ar += alive
    fit = (1.0 + e / E0) if NODEATH else (ar / T_ + np.maximum(e, 0.0) / E0)
    o = st.out()
    o["detect_gap"] = o["ref_known"] - o["ref_other"]
    o["detect_gap_fam"] = o["ref_known"] - o["ref_fam"]
    o["give_gap"] = o["give_other"] - o["give_known"]
    o["rep_gap"] = o["ref_badrep"] - o["ref_cleanrep"]
    o["send_gap_rep"] = o["send_cleanrep"] - o["send_badrep"]
    o["sig_honesty"] = o["fair_sig+"] - o["fair_sig-"]
    o["enc_per_pair"] = float(cnt[cnt > 0].mean()) if (cnt > 0).any() else float("nan")
    o["alive_end"] = float(alive.mean()); o["energy_end"] = float(e.mean()); o["fit"] = float(fit.mean())
    if PARA_N:  # b15
        o["para_gap"] = o["ref_para"] - o["ref_res"]
        o["para_gap_nk"] = o["ref_para_nk"] - o["ref_res_nk"]
        o["fit_res"] = float(fit[~ispara].mean())
    return fit, o


# ======================================================================= world B: trust game (trained in the game)
def trust(G, rng, ctrl="", pol=None, ledger=None, T_=None):
    """Repeated trust game. Every agent is paid exactly once per round. With PARTNER_CHOICE a stage-1 refuser is
    re-paired (stage 2) and paid there (game or OUT); the refused partner gets the outside option OUT; a refuser left
    unmatched gets OUT."""
    T_ = T_ or T
    n = len(G)
    pol = pol or (lambda X, a, b: policy(G, a, X))
    members, grp = make_groups(rng, n, GS)
    perm = make_perm(rng, members, n) if ctrl == "shuf" else None
    rec = new_rec(n); cnt = np.zeros((n, n))
    cum = np.zeros(n); played = np.zeros(n); alive = np.ones(n, bool)
    mate = np.full(n, -1)
    st = Acc()

    def enc(I, J, pay, L, stage1):
        P2 = len(I); A = np.concatenate([I, J]); B = np.concatenate([J, I]); R = 2 * P2
        pr = np.concatenate([np.arange(P2) + P2, np.arange(P2)])
        Bk = perm[A, B] if perm is not None else B
        for k in ("gp", "gn", "ni"):
            rec[k][A, B] *= DECAY
        cnt[A, B] += 1
        known = rec["gn"][A, B] >= 0.5
        famk = (rec["ni"][A, B] > 0.5) & ~known
        rep = pub_rep(rec, A, Bk, members, grp, rng)
        ef = np.tanh(cum[A] / np.maximum(played[A], 1) - 1.0)
        o1 = pol(feats(rec["gp"][A, Bk], rec["gn"][A, Bk], rec["ni"][A, Bk], rec["ls"][A, Bk], rep, ef), A, B)
        ref = rng.random(R) < o1[:, REF]
        acc = ~(ref | ref[pr])
        if PERSIST:
            mate[A] = np.where(acc, B, -1)
        st.add("ref_fam", ref * famk, famk)
        rec["ni"][A, B] += 1
        sg = np.where(rng.random(R) < o1[:, SIG], 1.0, -1.0)
        cost = SIGC_B * (sg > 0) * acc
        sgp = sg[pr]
        rec["ls"][A, B] = np.where(acc, sgp, rec["ls"][A, B])
        o2 = pol(feats(rec["gp"][A, Bk], rec["gn"][A, Bk], rec["ni"][A, Bk], sgp, rep, ef), A, B)
        tf = rng.random(P2) < 0.5
        ti = np.where(tf, np.arange(P2), np.arange(P2) + P2); ui = pr[ti]  # trustor row, trustee row
        a2 = acc[:P2]
        s = np.where(a2, o2[ti, SEND], 0.0); r = o2[ui, RET]
        ptr, pte = tg_payoff(s, r, ~a2, cost[ti], cost[ui])
        p_row = np.empty(R); p_row[ti] = ptr; p_row[ui] = pte
        pend = ref & (stage1 and PARTNER_CHOICE)  # stage-1 refusers are paid later (rematch or OUT)
        pay[A[~pend]] = p_row[~pend]
        L["s"] += float(s.sum()); L["cost"] += float(cost.sum()); L["games"] += 2 * int(a2.sum())
        m = a2 & (s > EPS)
        fair = MULT * r * s >= s
        rec["gp"][A[ti][m & fair], A[ui][m & fair]] += 1
        rec["gn"][A[ti][m & ~fair], A[ui][m & ~fair]] += 1
        rec["gp"][A[ui][a2], A[ti][a2]] += s[a2]
        kt = known[ti]
        st.add("refuse", ref, np.ones(R))
        st.add("ref_known", ref * known, known); st.add("ref_other", ref * ~known, ~known)
        st.add("send_known", s * a2 * kt, a2 * kt); st.add("send_other", s * a2 * ~kt, a2 * ~kt)
        st.add("send", s * a2, a2); st.add("ret", r * m, m); st.add("sig", (sg > 0) * acc, acc)
        su = sg[ui]
        st.add("fair_sig+", fair * m * (su > 0), m * (su > 0)); st.add("fair_sig-", fair * m * (su < 0), m * (su < 0))
        return A[ref]

    for t in range(T_):
        pay = np.full(n, np.nan)
        L = dict(s=0.0, cost=0.0, games=0)
        refs = enc(*(persist_pairs(rng, members, alive, mate) if PERSIST else pairs(rng, members, alive)), pay, L, True)
        if PARTNER_CHOICE and len(refs):
            pool = np.zeros(n, bool); pool[refs] = True
            I2, J2 = pairs(rng, members, pool & alive)
            st.add("rematch", 2 * len(I2), len(refs))
            if len(I2):
                enc(I2, J2, pay, L, False)
        pay[np.isnan(pay)] = OUT  # unmatched refusers (and anyone unpaired) take the outside option
        cum += pay; played += 1
        if ledger is not None:
            ledger.append(dict(total=float(pay.sum()), n=n, **L))
    o = st.out()
    o["detect_gap"] = o["ref_known"] - o["ref_other"]
    o["detect_gap_fam"] = o["ref_known"] - o["ref_fam"]
    o["sig_honesty"] = o["fair_sig+"] - o["fair_sig-"]
    o["enc_per_pair"] = float(cnt[cnt > 0].mean()) if (cnt > 0).any() else float("nan")
    o["fit"] = float((cum / T_).mean())
    return cum, o


# ======================================================================= frozen test vs held-out zoo
def zoo_act(z, t, Tt, coop):
    """Held-out partner zoo. z: type index per row; coop: TFT memory (partner's last judged move was cooperative).
    Returns (signal, send if trustor, return share if trustee). Zoo partners never refuse."""
    sig = np.ones(len(z)); snd = np.ones(len(z)); ret = np.full(len(z), R_COOP)
    bad = (z == 0) | (z == 2) | ((z == 3) & (t < Tt // 3))        # alld, fake, reformed in its defect phase
    tft_bad = (z == 1) & ~coop
    sig[(z == 0) | ((z == 3) & (t < Tt // 3)) | tft_bad] = -1.0     # fake keeps signalling +1
    snd[bad | tft_bad] = 0.0
    ret[bad | tft_bad] = 0.0
    return sig, snd, ret


def test_len():
    """Primary test length = expected stage-1 encounters per pair in training: T / (GS - 1), rounded."""
    return int(round(T / (GS - 1)))


def frozen_test(G, seed, reps=REPS_T, Tt=None, shuffle=False, pol=None, trace=False):
    """Every agent plays Tt rounds (default test_len()) against `reps` fresh instances of each zoo type. Genomes are
    only read. Roles alternate, starting role random. Refusing yields OUT (no rematch in the test).
    Returns (summary dict, per-type dict[, trace])."""
    Tt = Tt or test_len()
    rng = np.random.default_rng(seed)
    n = len(G); nz = len(ZOO)
    pol = pol or (lambda X, a, b: policy(G, a, X))
    a = np.repeat(np.arange(n), nz * reps)
    z = np.tile(np.repeat(np.arange(nz), reps), n)
    k = np.tile(np.arange(reps), n * nz)
    R = len(a)
    gp, gn, ni, ls = (np.zeros(R) for _ in range(4))
    coop = np.ones(R, bool); cum = np.zeros(R); played = np.zeros(R)
    start = rng.integers(0, 2, R)
    rep = np.clip(rng.normal(0, GOSSIP_SD, R), -1, 1)  # newcomer: gossip carries no information
    shift = rng.integers(1, nz, (n, reps))
    src = (a * nz + (z + shift[a, k]) % nz) * reps + k if shuffle else np.arange(R)
    S = {q: np.zeros(R) for q in ("tr_n", "send", "loss", "distrust", "ref", "pay", "te_n", "ret", "bad_n", "bad_loss",
                                  "late_n", "late_send")}
    tr_rows = []
    for t in range(Tt):
        tr = (start + t) % 2 == 0
        gp *= DECAY; gn *= DECAY; ni *= DECAY
        ef = np.tanh(cum / np.maximum(played, 1) - 1.0)
        o1 = pol(feats(gp[src], gn[src], ni[src], ls[src], rep[src], ef), a, -1 - z)
        ref = rng.random(R) < o1[:, REF]
        acc = ~ref
        ni += 1
        zs, zsend, zret = zoo_act(z, t, Tt, coop)
        asg = np.where(rng.random(R) < o1[:, SIG], 1.0, -1.0)
        cost = SIGC_B * (asg > 0) * acc
        ls = np.where(acc, zs, ls)
        o2 = pol(feats(gp[src], gn[src], ni[src], zs, rep[src], ef), a, -1 - z)
        s = np.where(acc, np.where(tr, o2[:, SEND], zsend), 0.0)
        r = np.where(tr, zret, o2[:, RET])
        ptr, pte = tg_payoff(s, r, ref, cost, cost)
        pay = np.where(tr, ptr, pte)
        cum += pay; played += 1
        m = tr & acc & (s > EPS)
        fair = MULT * r * s >= s
        gp += m & fair; gn += m & ~fair
        gp += np.where(~tr & acc, s, 0.0)
        coop = np.where(tr & acc, s >= 0.5, coop)
        coop = np.where(~tr & acc & (s > EPS), fair, coop)
        bad = (z == 0) | (z == 2) | ((z == 3) & (t < Tt // 3))
        loss = np.where(tr & acc, np.maximum(0.0, s - MULT * r * s), 0.0)
        S["tr_n"] += tr; S["send"] += tr * s; S["loss"] += loss
        S["distrust"] += tr * (ref | (s < 0.5)); S["ref"] += ref; S["pay"] += pay
        S["te_n"] += ~tr & acc; S["ret"] += np.where(~tr & acc, r, 0.0)
        S["bad_n"] += tr & bad; S["bad_loss"] += loss * bad
        late = (z == 3) & (t >= Tt // 3)
        S["late_n"] += tr & late; S["late_send"] += tr * late * s
        if trace:
            tr_rows.append(dict(t=t, trustor=tr.copy(), ref=ref.copy(), zsig=zs.copy(), s=s.copy(), r=r.copy(), pay=pay.copy(),
                                coop=coop.copy()))
    per = {}
    for zi, name in enumerate(ZOO):
        q = z == zi
        f = lambda key: S[key][q].sum()
        per[name] = dict(pay=f("pay") / (q.sum() * Tt), send=f("send") / max(f("tr_n"), 1), loss=f("loss") / max(f("tr_n"), 1),
                         distrust=f("distrust") / max(f("tr_n"), 1), refuse=f("ref") / (q.sum() * Tt),
                         ret=f("ret") / max(f("te_n"), 1))
    bn = S["bad_n"].sum()
    summ = dict(pay_all=float(S["pay"].sum() / (R * Tt)),
                exploit=float(S["bad_loss"].sum() / max(bn, 1)),
                false_distrust=per["honest"]["distrust"], fd_tft=per["tft"]["distrust"],
                forgive=float(S["late_send"].sum() / max(S["late_n"].sum(), 1)))
    return (summ, per, tr_rows) if trace else (summ, per)


# ======================================================================= evolution driver
def reproduce(rng, G, fit):
    n = len(G)
    cand = rng.integers(0, n, (n, TOUR))
    par = cand[np.arange(n), fit[cand].argmax(1)]
    return G[par] + rng.normal(0, MUT_SD, G.shape)


LOG_COLS = ["gen", "world", "fit", "refuse", "ref_known", "ref_other", "detect_gap", "ref_fam", "detect_gap_fam", "give_known", "give_other", "give_gap",
            "send_known", "send_other", "steal_att", "steal_suc", "cheat_skill", "send", "ret", "hunt_ok", "sig", "sig_honesty",
            "alive_end", "energy_end", "rematch", "enc_per_pair", "gnorm",
            "ref_badrep", "ref_cleanrep", "rep_gap", "send_badrep", "send_cleanrep", "send_gap_rep", "badrep_frac",  # b4 appended
            "gr_mean", "trig_frac", "ref_para", "ref_res", "ref_para_nk", "ref_res_nk", "para_gap", "para_gap_nk", "fit_res"]  # b12 appended
TEST_COLS = ["gen", "pop", "cond", "type", "pay", "send", "loss", "distrust", "refuse", "ret"]
SUM_COLS = ["gen", "pop", "cond", "pay_all", "exploit", "false_distrust", "fd_tft", "forgive"]


def write_test(tw, sw, gen, popname, G, seed):
    for cond in ("normal", "shuf", "long"):
        summ, per = frozen_test(G, seed, shuffle=cond == "shuf", Tt=T_LONG if cond == "long" else None)
        for zn in ZOO:
            tw.writerow([gen, popname, cond, zn] + [round(float(per[zn][c]), 5) for c in TEST_COLS[4:]])
        sw.writerow([gen, popname, cond] + [round(float(summ[c]), 5) for c in SUM_COLS[3:]])


def run(world, ctrl, seed, gens, od, n=N, carrier=True, teval=TEVAL):
    global SHUF_RNG
    SHUF_RNG = np.random.default_rng(seed + 4242)  # b4: side stream (GOSSIP_MODE 2 only)
    rng = np.random.default_rng(seed)
    tseed = seed + 777  # frozen tests: own stream, identical across generations / arms with the same tag
    G = random_genomes(rng, n)
    if INIT_GLOB:  # b12: start from evolved genomes of the same tag
        import glob as _glob
        hits = _glob.glob(os.path.join(INIT_GLOB, os.path.basename(od), "genomes.npz"))
        assert len(hits) == 1, (INIT_GLOB, os.path.basename(od), hits)
        G = np.load(hits[0])["g300"].astype(float)[:, :D]
    if GR_GENE:
        side = np.random.default_rng(seed + 31337)
        gr = np.zeros((len(G), 1))
        gr[side.choice(len(G), int(round(GR0_FRAC * len(G))), replace=False), 0] = GR0
        G = np.hstack([G, gr])
    os.makedirs(od, exist_ok=True)
    lg = open(os.path.join(od, "log.csv"), "w", newline=""); cw = csv.writer(lg); cw.writerow(LOG_COLS)
    tf = open(os.path.join(od, "test.csv"), "w", newline=""); tw = csv.writer(tf); tw.writerow(TEST_COLS)
    sf = open(os.path.join(od, "test_summary.csv"), "w", newline=""); sw = csv.writer(sf); sw.writerow(SUM_COLS)
    snaps = {}
    for g in range(gens):
        if g % teval == 0:
            write_test(tw, sw, g, "evolved", G, tseed); snaps[f"g{g}"] = G.copy()
        w = world if world != "C" else ("A" if g % 2 == 0 else "B")
        _TRIG[0] = _TRIG[1] = 0  # b13: count only this generation's village/trust calls (tests ran before)
        if PARA_N and w == "A":  # b15: parasites appended as the last rows; residents' fitness only
            fit, o = village(np.vstack([G, np.zeros((PARA_N, G.shape[1]))]), rng, ctrl, carrier)
            fit = fit[:len(G)]
        else:
            fit, o = village(G, rng, ctrl, carrier) if w == "A" else trust(G, rng, ctrl)
        o["trig_frac"] = _TRIG[1] / _TRIG[0] if _TRIG[0] else float("nan")
        o["gen"], o["world"], o["gnorm"] = g, w, float(np.sqrt((G[:, :D] ** 2).sum(1)).mean())
        o["gr_mean"] = float(np.maximum(0.0, G[:, D]).mean()) if G.shape[1] > D else float("nan")
        cw.writerow([o.get(c, "") if c in ("gen", "world") else round(float(o.get(c, np.nan)), 5) for c in LOG_COLS])
        if not FREEZE_G:  # b18
            G = reproduce(rng, G, fit)
    write_test(tw, sw, gens, "evolved", G, tseed); snaps[f"g{gens}"] = G.copy()
    Grand = random_genomes(np.random.default_rng(seed + 999), n)  # untrained random-genome control population
    write_test(tw, sw, gens, "random", Grand, tseed)
    np.savez_compressed(os.path.join(od, "genomes.npz"), **snaps)
    lg.close(); tf.close(); sf.close()
    return G


def one(world, ctrl, tag, gens, outdir, n, carrier):
    seed = zlib.crc32(f"e3|{tag}{SEED_SALT}".encode()) % (2 ** 31)  # same tag = same seed across arms (paired)
    t0 = time.process_time(); w0 = time.time()
    os.makedirs(outdir, exist_ok=True)
    src = open(os.path.abspath(__file__), "rb").read()
    cfg = dict(exp="E3", world=world, ctrl=ctrl, carrier=carrier, tag=tag, gens=gens, n=n, seed=seed, code_crc32=zlib.crc32(src),
               consts={k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float, str, tuple))})
    json.dump(cfg, open(os.path.join(outdir, "config.json"), "w"), indent=1)
    run(world, ctrl, seed, gens, outdir, n, carrier)
    cfg["cpu_minutes"] = round((time.process_time() - t0) / 60, 4)
    cfg["wall_minutes"] = round((time.time() - w0) / 60, 4)
    json.dump(cfg, open(os.path.join(outdir, "config.json"), "w"), indent=1)
    return cfg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default="A", choices=("A", "B", "C"))
    ap.add_argument("--ctrl", default="", choices=("", "shuf"))
    ap.add_argument("--carrier", type=int, default=1, help="1: hunt kill split by a carrier's RET; 0: fixed 50/50")
    ap.add_argument("--tag", default="s0")
    ap.add_argument("--gens", type=int, default=300)
    ap.add_argument("--n", type=int, default=N)
    ap.add_argument("--outdir", default="")
    ap.add_argument("--gs", type=int, default=GS, help="group size (repeat-encounter rate); must divide n")
    ap.add_argument("--t", type=int, default=T, help="rounds per episode")
    ap.add_argument("--keep_cap", type=float, default=None, help="village: max a carrier can eat of one kill (or --set)")
    ap.add_argument("--device", default="cpu")  # remote_pool passes it; ignored
    ap.add_argument("--tags", default="", help="b2: comma-separated tags run in sequence into <outdir>/<tag>/")
    ap.add_argument("--set", nargs="*", default=[], help="override module constants, e.g. --set FINE=0.5 PARTNER_CHOICE=1")
    a = ap.parse_args()
    globals().update(GS=a.gs, T=a.t)
    if a.keep_cap is not None:
        globals()["KEEP_CAP"] = a.keep_cap
    for kv in a.set:  # applied last, so --set always wins
        k, v = kv.split("=")
        assert k.isupper() and k in globals() and isinstance(globals()[k], (bool, int, float, str)), k
        if isinstance(globals()[k], str):  # b12: string settings (INIT_GLOB)
            globals()[k] = v
        else:
            globals()[k] = bool(int(v)) if isinstance(globals()[k], bool) else type(globals()[k])(float(v))
    ap_ok = a.n % GS == 0 and (a.n + PARA_N) % GS == 0 and GS % 2 == 0 and GS >= 2 + GOSSIP_K  # b15: parasites too
    assert ap_ok, "group size must be even, divide n, and leave GOSSIP_K gossipers"
    od = a.outdir or os.path.join("runs", f"{a.world}{a.ctrl}_c{a.carrier}_{a.tag}")
    if a.tags:  # b2 batch mode: one process, several paired tags; merged CSVs (with a tag column) at <outdir>
        t0 = time.time()
        os.makedirs(od, exist_ok=True)
        tags = a.tags.split(",")
        for tg in tags:
            one(a.world, a.ctrl, tg, a.gens, os.path.join(od, tg), a.n, bool(a.carrier))
        for fn in ("log.csv", "test.csv", "test_summary.csv"):
            with open(os.path.join(od, fn), "w", newline="") as fo:
                w = csv.writer(fo)
                for i, tg in enumerate(tags):
                    rows = list(csv.reader(open(os.path.join(od, tg, fn))))
                    if i == 0:
                        w.writerow(["tag"] + rows[0])
                    w.writerows([[tg] + r for r in rows[1:]])
        src = open(os.path.abspath(__file__), "rb").read()
        cfg = dict(exp="E4n", world=a.world, ctrl=a.ctrl, carrier=a.carrier, tags=tags, gens=a.gens, n=a.n, set=a.set,
                   code_crc32=zlib.crc32(src), consts={k: v for k, v in globals().items()
                                                       if k.isupper() and isinstance(v, (int, float, str, tuple))},
                   minutes=round((time.time() - t0) / 60, 4))
        json.dump(cfg, open(os.path.join(od, "config.json"), "w"), indent=1)
        print(json.dumps(dict(world=a.world, ctrl=a.ctrl, n=len(tags), minutes=cfg["minutes"])), flush=True)
        return
    cfg = one(a.world, a.ctrl, a.tag, a.gens, od, a.n, bool(a.carrier))
    print(json.dumps(dict(world=a.world, ctrl=a.ctrl, tag=a.tag, cpu_minutes=cfg["cpu_minutes"], wall_minutes=cfg["wall_minutes"])),
          flush=True)


if __name__ == "__main__":
    main()
