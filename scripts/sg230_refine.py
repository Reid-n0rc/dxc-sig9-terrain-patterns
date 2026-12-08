"""Terrain-correct the SG-230 wires exactly like the main patterns -> sg230_refined.npz"""
import numpy as np
from pipeline import tocomp, combine
from sg230 import FREQS
from provenance import stamp
G = np.load("sg230_grids.npz")
OUT = {w + b: combine(tocomp(G["w%s%sn" % (w, b)]), tocomp(G["w%s%sm" % (w, b)]), f, 8.0) for w in "ABC" for b, f in FREQS}
np.savez("sg230_refined.npz", **OUT); stamp("sg230_refined.npz", inputs=["sg230_grids.npz", "terrain_profiles.npz"])
print("saved sg230_refined.npz")
