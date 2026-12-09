"""High-angle spread toward the downhill side: is it in the fields or in the far-field step's assumption about ground outside the box?
Recomputes gain from the saved real-terrain fields with different outside-ground heights. No new solves."""
import _paths
import numpy as np, openems_model as om
G = om.Ground(True, "../terr.npz"); Z = ("rule", 0., -3., -6., -9.)
for i in (1,):
    D = {p: om.load("runs/site_R25_s%s" % t, i) for p, t in ((0., "0"), (22.5, "225"), (45., "450"))}
    for L in (0, 45, 180):
        print("direction %d deg from the leg, outside height by rule %.2f m" % (L, G.outside(L + G.bearing)), flush=True)
        for e in (10, 30, 45, 60):
            o = []
            for z in Z:
                g = [om.gain(d, e, L - p, G.outside(L + G.bearing) if z == "rule" else z) for p, d in D.items()]; o.append("%s: %s spread %.2f" % (z, np.round(g, 1), np.ptp(g)))
            print("  el %2d  " % e + " | ".join(o), flush=True)
