# Batch 8: stakeholder-feedback manipulation check for paper 7. EXPLORATORY (written 21:35 PIT clock)
Paper 7 review 1 (M6): no readout measured the stakeholder feedback itself. e3d_sim.py = e3c_sim.py + logged
readouts fb_ok_low / fb_ok_high / fb_gap (hunt success when the poorer partner's pre-investment energy is below vs at
least INV_MAX), consuming no random numbers: every pre-existing log and test column is identical to e3c for the same
args (checked, 5 generations, PERSIST and PERSIST+INV_FREE). Re-runs batch 3's first block (tags _b3s00.._b3s09) of
arms P, PC, PN, PI on PIT; its shared columns are expected to be byte-identical to the batch 3 runs (an extra check).
Exploratory manipulation check (not a new test): we expect fb_gap > 0 where investment draws on energy (P, PN) and
about 0 where it is free (PI, PC).
