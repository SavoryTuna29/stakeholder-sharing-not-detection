# Batch 2 results (12-02, 4:30 pm). Scored by b2_score_d1.py (= frozen b2_score.py + deviation D1); runs/b2_score.json

## E1b (confirmatory): 5/7 HIT. PRIMARY E1-3 MISS

| arm | NT | TR | R (gen 200-299) | p | lt |
|---|---|---|---|---|---|
| k0 | 0.000 | 0.726 | 0.743 | 0.51 | 2.33 |
| k4 | 0.222 | 0.827 | 0.889 | 0.85 | 2.43 |
| k8 | 0.295 | 0.862 | 0.964 | 0.87 | 2.29 |
| k16 | 0.505 | 0.959 | 1.097 | 0.90 | 2.83 |
| k32 | 0.606 | 1.005 | 1.175 | 0.86 | 3.52 |
| k64 | 0.729 | 1.061 | 1.226 | 0.82 | 4.12 |
| k128 | 0.757 | 1.076 | 1.251 | 0.74 | 4.31 |
| kinf | 0.812 | 1.103 | 1.292 | 0.50 | 4.60 |
| k64p1 | 0.757 | 1.076 | 1.239 | 1.00 | 4.35 |
| k64p25 | 0.544 | 0.979 | 1.156 | 0.25 | 3.32 |
| f16 | -0.105 | 0.676 | 0.703 | 0.49 | -0.96 |
| f64 | -0.153 | 0.654 | 0.688 | 0.51 | -1.28 |

Contrasts (paired, 30 seeds, 95% bootstrap CI; positive seeds out of 30):

- E1-1 TR k64p1 - k16: +0.117 [0.092, 0.140] (29/30 positive)
- E1-3a R kinf - k64p1: +0.053 [0.048, 0.059] (30/30 positive)
- E1-3b TR k64p1 - kinf: -0.028 [-0.042, -0.014] (8/30 positive)
- E1-4 TR k64p1 - k64: +0.014 [-0.004, 0.033] (16/30 positive)
- E1-5 R k64p25 - k16: +0.059 [0.052, 0.066] (29/30 positive)
- E1-6 TR f16 - k0: -0.050 [-0.076, -0.023] (8/30 positive)

Hits: E1-1 HIT, E1-2 HIT, E1-3 miss, E1-4 miss, E1-5 HIT, E1-6 HIT, E1-7 HIT

- **E1-3 MISS (primary).** Floats beat the 64-bit code on BOTH halves: training (+0.053) AND transfer (+0.028).
  There is no train/transfer dissociation; wider is better everywhere. The registered rival reading (quantisation as
  a regulariser) is also not supported.
- **E1-4 MISS.** The evolved p (0.82) costs only +0.014 transfer, and the CI includes 0.
- **E1-1 HIT.** The ratchet no longer saturates at 16 bits: NT rises strictly over k = 4..64 (E1-2) and keeps
  rising to k128 and kinf.
- **Sanity (E1-6, E1-7):** foreign-world messages are distrusted (lt about -1) and cost transfer (-0.050). The
  ceiling is identical across arms and never beaten.

## E3b (EXPLORATORY; calibration failed before the runs): no discrimination evolves

### E3B (PERSIST only)
| arm | disc (honest - cheaters send) | pay vs zoo | exploit | false distrust |
|---|---|---|---|---|
| A | -0.018 | 1.373 | 0.614 | 0.24 |
| B | 0.003 | 1.521 | 0.003 | 0.99 |
| C | 0.002 | 1.464 | 0.038 | 0.97 |
| Ashuf | 0.012 | 1.334 | 0.536 | 0.35 |
| Bshuf | 0.018 | 1.501 | 0.009 | 0.98 |
| Anc | -0.035 | 1.220 | 0.808 | 0.18 |
| A@rand | 0.004 | 1.136 | 0.253 | 0.74 |

Hits (exploratory): E3-1 miss, E3-2 miss, E3-3 miss, E3-4 miss, E3-5 HIT, E3-6 miss, E3-7 miss; A detect_gap_fam -0.015 [-0.047, 0.007]; A steal 0.07, alive 0.51, fair share 0.24

### E3B5 (PERSIST + c5: turnover 0.2, theft 1.0, fine 0.5, passive detection 0.1)
| arm | disc (honest - cheaters send) | pay vs zoo | exploit | false distrust |
|---|---|---|---|---|
| A | -0.026 | 1.153 | 0.311 | 0.65 |
| B | 0.002 | 1.515 | 0.002 | 1.00 |
| C | -0.005 | 1.455 | 0.118 | 0.88 |
| Ashuf | -0.008 | 1.196 | 0.336 | 0.60 |
| Bshuf | 0.007 | 1.503 | 0.005 | 0.99 |
| Anc | 0.020 | 1.206 | 0.773 | 0.17 |
| A@rand | 0.004 | 1.136 | 0.253 | 0.74 |

Hits (exploratory): E3-1 miss, E3-2 miss, E3-3 miss, E3-4 miss, E3-5 HIT, E3-6 miss, E3-7 miss; A detect_gap_fam -0.029 [-0.049, -0.010]; A steal 0.87, alive 0.19, fair share 0.25

- No population discriminates honest from cheating partners: disc is between -0.035 and +0.020 in every arm at
  both settings.
- The village (A) evolves naive cooperation: exploit 0.61, false distrust 0.24.
- The trust game (B) evolves blanket distrust: sends about 0, false distrust 0.99, and it still has the best zoo payoff.
- C (mix) beats A on zoo payoff (E3-5 HIT at both settings) by being closer to B.
- Mechanism hypothesis only: persistence makes fair sharing pay through the partner's survival (a stakeholder effect),
  so selection never needs conditional refusal, and the test's cheaters meet a naive partner.
