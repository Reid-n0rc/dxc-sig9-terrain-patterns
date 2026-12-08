"""Terrain-correct the SG-230 wires exactly like the main patterns -> sg230_refined.npz"""
import numpy as np
from doublet import tocomp, shift, els
from terrain_w import w_mesa, kedge
from provenance import stamp
G = np.load("sg230_grids.npz"); OUT = {}
for w in "ABC":
    for b, f in [("80", 3.525), ("160", 1.820)]:
        lam = 299.792458 / f; W = w_mesa(8.0, lam); K = kedge(lam)
        gn, gm = tocomp(G["w%s%sn" % (w, b)]), tocomp(G["w%s%sm" % (w, b)])
        base = np.stack([np.interp(np.clip(els + shift[a], 0, 89), els, gn[:, a]) for a in range(360)], axis=1)
        OUT[w + b] = W * gm + (1 - W) * base - K
np.savez("sg230_refined.npz", **OUT); stamp("sg230_refined.npz", inputs=["sg230_grids.npz", "terrain_profiles.npz"])
print("saved sg230_refined.npz")
