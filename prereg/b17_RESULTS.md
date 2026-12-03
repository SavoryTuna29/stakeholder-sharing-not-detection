# Batch 17 results (scored 2026-12-03 03:48:23 PIT clock): both halves of "free investment" lower sharing; theft does not mediate it

## Gates
- **Hashes:** all OK.
- **Runs:** 210 of 210; one code version (crc 1373329332, msi).
- **Manipulation gate:** PASSED, strict (0 identical pairs on every registered contrast; all switches recorded).
- **Deviation D1** (b17_deviations.md): the frozen scorer crashed on the registered undefined state before printing
  anything. b17_score_d1.py adds a missing-key guard; no definition changes.
- **Undefined (no share in window):** P _b17s01, _b17s18; PN _b17s01, _b17s27; Pns _b17s03.

## Confirmatory (ret = returned share, gens 200–299; paired over seeds)
| ID | Contrast | Mean [95% CI] | pos | Verdict |
|---|---|---|---|---|
| **P-1** | P − Pcost > 0 (no energy cost of investing) | +0.131 [+0.093, +0.170] | 25/28 | **HIT** |
| **P-2** | P − Pcap > 0 (investment not capped by energy) | +0.091 [+0.040, +0.144] | 20/28 | **HIT** |
| **P-3** | (P − PI) − (Pns − PIns) > 0 (theft mediates) | −0.038 [−0.099, +0.020] | 11/27 | miss |
| P-4 | Pns − PIns > 0 (free investment, theft off) | +0.153 [+0.115, +0.193] | 26/29 | HIT |
| P-5 | P − PI > 0 (replicates Study 2 ST-3) | +0.109 [+0.061, +0.153] | 22/28 | HIT |
| P-6 | P − PN, CI upper < 0.05 (replicates ST-2) | −0.058 [−0.143, +0.022] | 9/27 | HIT |

Cells:
| | P | PI | Pcost | Pcap | PN | Pns | PIns |
|---|---|---|---|---|---|---|---|
| ret | 0.243 | 0.134 | 0.108 | 0.157 | 0.299 | 0.247 | 0.094 |
| steal_att | 0.10 | 0.70 | 0.61 | 0.16 | 0.19 | 0 | 0 |
| alive_end | 0.58 | 0.98 | 0.97 | 0.50 | 1.00 | 0.68 | 1.00 |

## Reading
- Paper 7's "free investment" effect replicates (P-5).
- It is not a by-product of theft. With theft switched off, free investment lowers sharing just as much (P-4:
  0.15), and the interaction is null, leaning the other way (P-3).
- Both components lower sharing on their own:
  - removing the energy COST of investing: −0.13, the larger effect; theft also rises six-fold, since agents keep
    their energy;
  - removing the energy CAP: −0.09, with theft barely changed.
  So the stakeholder link has (at least) two working parts: a partner's investment depends on its energy, and
  investing costs energy.
- Removing death alone does not lower sharing (P-6; PN is if anything higher).
- **Implication for paper 7 v2:** it can state that the stakeholder effect is not carried by the theft side effect,
  and that both the cost and the cap channel matter.
