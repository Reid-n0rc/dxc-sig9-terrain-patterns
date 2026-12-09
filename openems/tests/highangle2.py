"""Which outside-height rule gives gains that do not depend on mesh angle? Real-terrain fields, 24.9 MHz, eight directions.
rule A (production): mean terrain 60-150 m out. rule B: mean terrain 45-60 m out (just inside the box face). No new solves."""
import _paths
import numpy as np, openems_model as om
G = om.Ground(True, "../terr.npz"); D = {p: om.load("runs/site_R25_s%s" % t, 1) for p, t in ((0., "0"), (22.5, "225"), (45., "450"))}; EL = (5, 10, 20, 30, 45, 60)
for nm, r0, r1 in (("A 60-150 m", 60, 150), ("B 45-60 m", 45, 60), ("C 30-60 m", 30, 60)):
    S = []; H = []
    for L in range(0, 360, 45):
        z = G.outside(L + G.bearing, r0, r1); H.append(z); S.append([np.ptp([om.gain(d, e, L - p, z) for p, d in D.items()]) for e in EL])
    S = np.array(S); print("rule %s: heights by direction %s" % (nm, np.round(H, 1))); print("   largest spread at 5/10/20/30/45/60 deg: %s ; mean: %s" % (np.round(S.max(0), 2), np.round(S.mean(0), 2)), flush=True)
