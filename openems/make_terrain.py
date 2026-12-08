"""Ground heights for openEMS -> terr.npz: 1 m grid relative to the mast, rotated so that +y is the 80 m leg.
Run again if the site or the bearing changes. That changes the fingerprint, so every case must then be solved again."""
import paths, math, sys, numpy as np
from scipy.ndimage import distance_transform_edt, map_coordinates
from model2 import B80
D = np.load("../data/lidar_dem.npz"); d = D["dem"].astype(float); x0, y0, r = float(D["x0"]), float(D["y0"]), float(D["res"]); SX, SY = 340630.2, 4319903.7
i0, j0, n = int((SY - y0) / r), int((SX - x0) / r), 200; w = d[i0-n:i0+n+1, j0-n:j0+n+1]; bad = np.isnan(w); w = w[tuple(distance_transform_edt(bad, return_distances=False, return_indices=True))]      # gaps: nearest cell
g = np.arange(-250, 251.); X, Y = np.meshgrid(g, g, indexing="ij"); b = math.radians(B80); E = X * math.cos(b) + Y * math.sin(b); N = -X * math.sin(b) + Y * math.cos(b)
f = lambda E, N: map_coordinates(w, [(N + SY - y0) / r - (i0 - n) - .5, (E + SX - x0) / r - (j0 - n) - .5], order=1)
Z = f(E, N) - f(np.array([0.]), np.array([0.]))[0]; print("gap-filled cells within 12 m: %.0f%%" % (100 * bad[n-6:n+7, n-6:n+7].mean()))
print("height 10 m from the mast:", {k: round(float(f(np.array([10 * math.sin(math.radians(a))]), np.array([10 * math.cos(math.radians(a))]))[0] - f(np.array([0.]), np.array([0.]))[0]), 1) for k, a in (("N", 0), ("NW", 315), ("S", 180))})
if sys.argv[1:] == ["check"]: T = np.load("terr.npz"); e = abs(T["Z"] - Z).max(); print("largest difference from terr.npz: %.4f m" % e); sys.exit(e > 1e-3 or float(T["b"]) != B80)
np.savez("terr.npz", g=g, Z=Z, b=B80)
