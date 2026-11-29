"""Detect real tree canopy at each surveyed point from LiDAR non-ground returns.
Answers two things at once: which candidate points actually have a tree, and
how tall it is (the open variable in the span analysis)."""
import laspy, numpy as np, glob, math
from scipy.ndimage import distance_transform_edt

SX, SY = 340630.2, 4319903.7
d = np.load("lidar_dem.npz")
dem, x0, y0, res = d["dem"], float(d["x0"]), float(d["y0"]), float(d["res"])
idx = distance_transform_edt(~np.isfinite(dem), return_distances=False, return_indices=True)
demf = dem[tuple(idx)]
def gz(X, Y):
    return float(demf[int(round((Y - y0)/res)), int(round((X - x0)/res))])

PTS = {"T1": (-6.0, -5.9), "T2": (0.8, -1.4), "T3": (29.7, 8.1), "T4": (15.6, 17.5),
       "T5": (8.8, 17.0),  "T6": (4.0, 18.3), "T7": (0.4, 14.6), "MAST": (0.0, 0.0)}

# collect ALL returns (any classification) near the lot, newest survey preferred
pts = []
for f in sorted(glob.glob(r"C:\Users\kc0id\Downloads\*.laz")):
    if "Statewide_2018" not in f:    # 2018 is densest; vegetation best sampled
        continue
    las = laspy.read(f)
    x = np.asarray(las.x); y = np.asarray(las.y); z = np.asarray(las.z)
    c = np.asarray(las.classification)
    m = (np.abs(x - SX) < 60) & (np.abs(y - SY) < 60)
    if m.any():
        pts.append(np.column_stack([x[m], y[m], z[m], c[m]]))
        print("%s: %d returns within 60 m of the mast" % (f.split("\\")[-1], m.sum()))
if not pts:
    raise SystemExit("no returns near the site")
A = np.vstack(pts)
print("total %d returns; classes present: %s" % (len(A), sorted(set(A[:,3].astype(int)))))

print()
print("point   returns  ground z   canopy top   HEIGHT   verdict")
RAD = 3.0
for k, (e, n) in PTS.items():
    X, Y = SX + e, SY + n
    m = (np.abs(A[:,0] - X) < RAD) & (np.abs(A[:,1] - Y) < RAD)
    sub = A[m]
    g = gz(X, Y)
    if len(sub) == 0:
        print("%-5s   %6d   %7.1f   %10s   %6s   no data" % (k, 0, g, "-", "-")); continue
    nonground = sub[sub[:,3] != 2]
    if len(nonground) == 0:
        print("%-5s   %6d   %7.1f   %10s   %6s   bare ground - NO TREE" % (k, len(sub), g, "-", "-")); continue
    top = np.percentile(nonground[:,2], 98)
    h = top - g
    tall = (nonground[:,2] - g) > 3.0
    frac = tall.sum() / max(len(sub), 1)
    verdict = ("TREE  %.0f ft" % (h/0.3048)) if (h > 4 and tall.sum() >= 15) else \
              ("low scrub/clutter" if h > 1.5 else "bare ground - NO TREE")
    print("%-5s   %6d   %7.1f   %10.1f   %5.1f m   %s  (%d returns >3 m, %.0f%%)" %
          (k, len(sub), g, top, h, verdict, tall.sum(), 100*frac))
