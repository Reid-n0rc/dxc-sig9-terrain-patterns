"""Elevation data integrity audit:
1. LiDAR-derived DEM vs USGS 1" DEM bias/scatter in overlap (datum & seam check)
2. LiDAR coverage in the critical near-field annulus (where splice weights are read)
3. nearest-fill distance for gap-filled cells in that annulus
4. site elevation cross-check across sources
5. per-source (2006 vs 2012 LiDAR) vertical agreement in their overlap
6. profile continuity across the LiDAR -> DEM handoff
"""
import numpy as np, math, rasterio, laspy, glob
from scipy.ndimage import distance_transform_edt
from pyproj import Transformer

SX, SY = 340630.2, 4319903.7
d = np.load("lidar_dem.npz")
dem, x0, y0, res = d["dem"], float(d["x0"]), float(d["y0"]), float(d["res"])
ny, nx = dem.shape
valid = np.isfinite(dem)
dist_px, idx = distance_transform_edt(~valid, return_distances=True, return_indices=True)
demf = dem[tuple(idx)]

src_n = rasterio.open("usgs1_n40w095.tif"); bn = src_n.read(1)
src_s = rasterio.open("usgs1_n39w095.tif"); bs = src_s.read(1)
t_inv = Transformer.from_crs("EPSG:26915", src_n.crs, always_xy=True)

def usgs_at(xs, ys):
    lon, lat = t_inv.transform(np.asarray(xs), np.asarray(ys))
    lon = np.atleast_1d(lon); lat = np.atleast_1d(lat)
    out = np.empty(len(lon))
    north = lat >= 39.0
    for m, sb, tr in [(north, bn, src_n.transform), (~north, bs, src_s.transform)]:
        if m.any():
            r, c = rasterio.transform.rowcol(tr, lon[m], lat[m])
            r = np.clip(np.atleast_1d(r), 0, sb.shape[0]-1); c = np.clip(np.atleast_1d(c), 0, sb.shape[1]-1)
            out[m] = sb[r, c]
    return out

print("=" * 72)
print("1. LiDAR DEM vs USGS 1-arcsec DEM  (vertical datum / seam check)")
rng = np.random.default_rng(0)
iy, ix = np.nonzero(valid)
pick = rng.choice(len(iy), size=min(40000, len(iy)), replace=False)
xs = x0 + ix[pick] * res; ys = y0 + iy[pick] * res
zl = dem[iy[pick], ix[pick]]
zu = usgs_at(xs, ys)
diff = zl - zu
print("   n=%d  mean %+.2f m  median %+.2f m  sd %.2f m  p5 %+.2f  p95 %+.2f" %
      (len(diff), diff.mean(), np.median(diff), diff.std(), np.percentile(diff, 5), np.percentile(diff, 95)))
print("   -> a mean near 0 means the two sources share a vertical datum;")
print("      |mean| > ~0.5 m would mean a NAVD88/NGVD29 or geoid-model mismatch.")

print()
print("2. LiDAR coverage in the near-field annulus used by the splice weights")
for lo, hi, label in [(0, 30, "0-30 m"), (30, 180, "30-180 m (weights)"), (180, 500, "180-500 m")]:
    tot = cov = 0; worst = []
    for ia in range(72):
        a = math.radians(ia * 5); ux, uy = math.sin(a), math.cos(a)
        n = c = 0
        for r in range(max(lo, 2), hi, 4):
            jx = int(round((SX + r*ux - x0)/res)); jy = int(round((SY + r*uy - y0)/res))
            if 0 <= jx < nx and 0 <= jy < ny:
                n += 1; c += bool(valid[jy, jx])
        tot += n; cov += c
        if n: worst.append((c/n, ia*5))
    worst.sort()
    print("   %-20s overall %4.0f%% real LiDAR | worst azimuths: %s" %
          (label, 100*cov/max(tot,1), ", ".join("az%d %.0f%%" % (w[1], 100*w[0]) for w in worst[:4])))

print()
print("3. How far away is the nearest real LiDAR point for gap-filled cells (30-180 m ring)")
fills = []
for ia in range(72):
    a = math.radians(ia*5); ux, uy = math.sin(a), math.cos(a)
    for r in range(30, 180, 6):
        jx = int(round((SX + r*ux - x0)/res)); jy = int(round((SY + r*uy - y0)/res))
        if 0 <= jx < nx and 0 <= jy < ny and not valid[jy, jx]:
            fills.append(dist_px[jy, jx] * res)
fills = np.array(fills)
if len(fills):
    print("   %d filled samples | median %.1f m, p90 %.1f m, max %.1f m from real data" %
          (len(fills), np.median(fills), np.percentile(fills, 90), fills.max()))
else:
    print("   no gap-filled samples in the ring")

print()
print("4. Site elevation cross-check")
jx = int(round((SX-x0)/res)); jy = int(round((SY-y0)/res))
win = dem[jy-3:jy+4, jx-3:jx+4]
print("   LiDAR cell            : %.2f m   (7x7 median %.2f, valid %d/49)" %
      (demf[jy, jx], np.nanmedian(win), np.isfinite(win).sum()))
print("   USGS 1\" DEM           : %.2f m" % usgs_at([SX], [SY])[0])
print("   value used by model   : 253.20 m")

print()
print("5. 2006 vs 2012 LiDAR agreement (independent surveys, same ground)")
pts = {}
for f in glob.glob(r"C:\Users\kc0id\Downloads\*.laz"):
    try: las = laspy.read(f)
    except Exception: continue
    g = las.classification == 2
    key = "2006" if "JOHNSONCO_2006" in f else "2012"
    arr = np.column_stack([np.asarray(las.x[g]), np.asarray(las.y[g]), np.asarray(las.z[g])])
    pts.setdefault(key, []).append(arr)
grids = {}
for k, v in pts.items():
    P = np.vstack(v)
    gx = ((P[:,0]-x0)/res).astype(int); gy = ((P[:,1]-y0)/res).astype(int)
    m = (gx>=0)&(gx<nx)&(gy>=0)&(gy<ny)
    acc = np.zeros(nx*ny); cnt = np.zeros(nx*ny)
    flat = gy[m]*nx+gx[m]
    np.add.at(acc, flat, P[m,2]); np.add.at(cnt, flat, 1)
    g2 = np.full(nx*ny, np.nan); ok = cnt>0; g2[ok] = acc[ok]/cnt[ok]
    grids[k] = g2.reshape(ny, nx)
    print("   %s survey: %d ground pts, %d cells" % (k, len(P), ok.sum()))
if len(grids) == 2:
    both = np.isfinite(grids["2006"]) & np.isfinite(grids["2012"])
    dd = (grids["2012"] - grids["2006"])[both]
    print("   overlap cells %d | mean %+.3f m  median %+.3f m  sd %.3f m" %
          (both.sum(), dd.mean(), np.median(dd), dd.std()))
    print("   -> |mean| under ~0.15 m means the two epochs share a datum and agree.")

print()
print("6. Profile continuity at the LiDAR -> USGS handoff (per azimuth)")
T = np.load("terrain_profiles.npz"); R = T["r"]; prof = T["prof"]
jumps = []
for ia in range(72):
    a = math.radians(ia*5); ux, uy = math.sin(a), math.cos(a)
    src = []
    for r in R:
        jx = int(round((SX + r*ux - x0)/res)); jy = int(round((SY + r*uy - y0)/res))
        src.append(bool(0 <= jx < nx and 0 <= jy < ny and valid[jy, jx]))
    src = np.array(src)
    sw = np.nonzero(src[:-1] != src[1:])[0]
    for k in sw:
        if R[k] < 2000:
            jumps.append((abs(prof[ia][k+1]-prof[ia][k]), ia*5, int(R[k])))
jumps.sort(reverse=True)
print("   source switches inside 2 km: %d | largest elevation steps:" % len(jumps))
for j in jumps[:6]:
    print("      %.2f m at az %3d, %4d m" % j)
print("   -> steps of a few metres are real terrain; >5 m at a switch would")
print("      indicate a source bias rather than topography.")
