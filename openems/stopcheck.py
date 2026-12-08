"""How much do results depend on when the run stops? Same 20 m folded element, three stopping limits."""
import paths, numpy as np, openems_geo as g, machine_check as t
from openems_model import build, load, gain
for end in (1e-4, 1e-5, 1e-6):
    M = build("runs/endtest", {"b": [(0., 0., g.GAP), (0., 0., 4.74), (.006, 0., 4.74), (.006, 0., 3.70)]}, [12.41e6, 14.46e6, 16.79e6], False, gap=g.GAP, rw=g.A, ae=g.AE, Rb=12.5, zbot=-8., ztop=12., dfar=.6, end=end, plate=.03, sig=1e6, pairs={"b": t.P})
    print("END %g: %.4f MHz" % (end, t.cross(*M["sweep"])[0]), "| Z", np.round(M["Z"], 2), "| gain at 10 deg", [round(gain(load("runs/endtest", i), 10, 0), 3) for i in range(3)], "| %.0f s" % M["seconds"], flush=True)
