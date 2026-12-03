# Provenance timeline (added 2026-12-02 after red-team review 1, M2)

All times are 2026-12-02, US Central, on the dispatching machine (PIT). They come from git commit times in the
authors' working repository and from the job runners' own logs, not from the time labels written inside the
design documents. **Several of those labels are wrong** (they were estimated, not read from a clock): the
calibration "5 pm" and "6 pm", batch 2 "4:25/4:30 pm", batch 3 "evening" and "5:10 pm", and batch 4 "7:20 pm" and
"frozen 7:25 pm". The frozen files cannot be edited without breaking their hashes, so this file corrects them.

msi (intel-1) runs its own clock 23 min 3 s ahead of PIT (measured at 20:07 PIT time); worker-side times below are
converted to PIT time.

## Study 1 (batch 2, E3b)
| Event | Time | Source |
|---|---|---|
| Calibration Try 0 (settings calA_p0, calA_p1, calB_p1; PERSIST on, no turnover) starts on msi | ~15:13:55 | worker dir creation, converted |
| Calibration plan committed: pass criterion, grid c1-c6 and selection rule, with Try 0's result | 15:15:35 | commit 4d66561 |
| Grid c1-c4 starts on msi | ~15:15:48 | worker dir creation, converted |
| Grid c5-c6 starts | ~15:16:18 | worker dir creation, converted |
| Batch 2 prereg, scorer and code frozen (hashed) | 15:22:31 | commit ddd80a8 |
| First scored batch 2 job starts | 15:22:46 | runs/b2_pool_msi.out, b2_pool_amd.out |
| Last scored job done | 16:18:34 | same logs |
| Results and deviation D1 committed | 16:20:04 | commit dba1482 |

So the pass criterion was declared after Try 0 and before the grid; the paper says so. Try 0 is reported as such.

## Study 2 (batch 3, stakeholder)
| Event | Time | Source |
|---|---|---|
| 3-seed pilot of the six arms (b3p_*) | finished by ~16:32 | run directories |
| Queue and scorer committed | 16:33:48 | commit 24803ea |
| Prereg frozen (hashed) | 16:34:45 | commit 68f8893 |
| First scored job starts | 16:34:54 | runs/b3_pool.out |
| Last scored job done | 17:02:58 | runs/b3_pool.out |
| Results committed | 17:03:40 | commit cbda0b9 |

The prior probabilities were written after the 3-seed pilot, which already showed the drop in sharing with free
investment (prereg sections 3-4). The paper says so.

## Study 3 (batch 4, gossip)
| Event | Time | Source |
|---|---|---|
| Pilot (throwaway seeds _b4cal00-09; arms G0, GC, GCC) | 19:11:21-19:13:19 | runs/b4_pilot.out |
| Code, tests and scorer committed | 19:15:01 | commit 176567b |
| Prereg frozen (hashed) | 19:15:02 | commit c7b042f |
| First scored job starts (PIT) | 19:15:12 | runs/b4_pit.out |
| Last scored job done | 19:35:17 | runs/b4_pit.out |
| Results committed | 19:35:57 | commit a2e97a3 |

The freeze preceded every scored job. The prereg's own "7:20 pm" and the hash file's "7:25 pm" are wrong labels;
the hash file's "code commit 176567b" is the commit that holds the hashed code, and c7b042f is the commit that holds
the frozen prereg and hash file (one second later).

## Added after Study 3 (from git commit times and runner logs)
| Item | Frozen (commit) | First run | Last run done | Host |
|---|---|---|---|---|
| §5b, batch 7 (partner-fixed control) | 21:05:37 (02b5209) | 21:05:48 | 21:16:07 | amd-3 |
| ST-7 addendum (batch 3a) | 21:19:58 (edb56c0) | 21:20:08 | 21:31:49 | amd-3 |
| §4 manipulation check (batch 8, exploratory) | note 21:35:36 (51aa90f) | 21:35:40 | 21:38:15 | amd-3 |
| §5c, batch 9 (random partners) | 21:39:38 (2dc4edb) | 21:42:19 | 22:00:34 | amd-3 |
| §6 intel-1 replicate of Study 3 (exploratory) | note 21:31:21 (9f8d8c0) | 21:31:26 | 22:27:33 | intel-1 |
| §6 intel-1 replicate of §5b (exploratory) | note addition 21:34:32 (a4d8cda) | 22:28:12 | 22:56:25 | intel-1 |

The runner logs cited here are shipped in `provenance/` (`*_pool.out` from the worker pool, `*_pit.out` from the PIT
runner), with `provenance/git_log_excerpt.txt` (commit hash, time with UTC offset, subject) for the freezes and notes.
