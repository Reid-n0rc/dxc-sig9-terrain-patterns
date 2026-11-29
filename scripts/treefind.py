"""Find the real trees from LiDAR: build a canopy height model (CHM) from
non-ground returns, then locate local maxima = tree crowns, with heights.
Objective - no GPS involved."""
import laspy, numpy as np, glob, math, json
from scipy.ndimage import distance_transform_edt, maximum_filter, gaussian_filter

SX, SY = 340630.2, 4319903.7
HALF = 70.0          # analyse +-70 m around the mast
RES = 1.0            # CHM resolution

d = np.load("lidar_dem.npz")
dem, x0, y0, res = d["dem"], float(d["x0"]), float(d["y0"]), float(d["res"])
idx = distance_transform_edt(~np.isfinite(dem), return_distances=False, return_indices=True)
demf = dem[tuple(idx)]

allpts = []
for f in sorted(glob.glob(r"C:\Users\kc0id\Downloads\*.laz")):
    try: las = laspy.read(f)
    except Exception: continue
    x = np.asarray(las.x); y = np.asarray(las.y); z = np.asarray(las.z)
    c = np.asarray(las.classification)
    m = (np.abs(x - SX) < HALF) & (np.abs(y - SY) < HALF)
    if m.any():
        allpts.append(np.column_stack([x[m], y[m], z[m], c[m]]))
        print("%-46s %6d returns in window" % (f.split("\\")[-1], m.sum()))
A = np.vstack(allpts)
area = (2*HALF)**2
print("total %d returns  (%.1f per m2)  classes %s" %
      (len(A), len(A)/area, sorted(set(A[:,3].astype(int)))))

n = int(2*HALF/RES)
chm = np.full((n, n), -9.0)
gx = ((A[:,0] - (SX-HALF))/RES).astype(int)
gy = ((A[:,1] - (SY-HALF))/RES).astype(int)
ok = (gx>=0)&(gx<n)&(gy>=0)&(gy<n)
# height above the bare-earth DEM for every return
gz = np.array([demf[int(round((yy-y0)/res)), int(round((xx-x0)/res))] for xx, yy in A[ok][:,:2]])
h = A[ok][:,2] - gz
np.maximum.at(chm, (gy[ok], gx[ok]), h)
chm[chm < -8] = 0.0
chm = gaussian_filter(np.clip(chm, 0, None), 0.8)

# local maxima = crowns
mx = maximum_filter(chm, size=7)
peaks = (chm == mx) & (chm > 5.0)
py_, px_ = np.nonzero(peaks)
cands = []
for yy, xx in zip(py_, px_):
    e = (xx + 0.5)*RES - HALF; nn = (yy + 0.5)*RES - HALF
    cands.append((math.hypot(e, nn), e, nn, float(chm[yy, xx])))
cands.sort()
print()
print("TREE CROWNS FOUND (height above local ground), nearest first:")
print("  #   east     north    range   bearing   height")
keep = []
for i, (r, e, nn, hh) in enumerate(cands):
    if r > 45: continue
    if any(math.hypot(e-k[0], nn-k[1]) < 5 for k in keep): continue
    keep.append((e, nn, hh, r))
    b = math.degrees(math.atan2(e, nn)) % 360
    print("  %2d  %+6.1f  %+6.1f   %5.1f    %5.1f    %4.1f m (%.0f ft)" %
          (len(keep), e, nn, r, b, hh, hh/0.3048))
    if len(keep) >= 18: break
np.savez("chm.npz", chm=chm, half=HALF, res=RES)
json.dump([{"e": round(k[0],1), "n": round(k[1],1), "h_m": round(k[2],1),
            "range": round(k[3],1), "bearing": round(math.degrees(math.atan2(k[0],k[1]))%360,1)}
           for k in keep], open("trees_lidar.json","w"), indent=1)
print("\nsaved chm.npz and trees_lidar.json")
