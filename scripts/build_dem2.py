"""Rebuild the 2 m bare-earth DEM from all available LiDAR surveys
(2006 Johnson County, 2012 AREA3 NE-A, 2018 KS Statewide), harmonising their
vertical datums onto the newest/densest survey before merging."""
import laspy, numpy as np, glob, json

RES = 2.0
survey_pts = {}
for f in sorted(glob.glob(r"C:\Users\kc0id\Downloads\*.laz")):
    try:
        las = laspy.read(f)
    except Exception as e:
        print("skip", f.split("\\")[-1], e); continue
    g = las.classification == 2
    if "JOHNSONCO_2006" in f: key = "2006"
    elif "Statewide_2018" in f: key = "2018"
    else: key = "2012"
    survey_pts.setdefault(key, []).append(
        np.column_stack([np.asarray(las.x[g]), np.asarray(las.y[g]), np.asarray(las.z[g])]))
    print("%s  %-46s %9d ground pts" % (key, f.split("\\")[-1], g.sum()))

PS = {k: np.vstack(v) for k, v in survey_pts.items()}
x0 = min(P[:, 0].min() for P in PS.values()); y0 = min(P[:, 1].min() for P in PS.values())
x1 = max(P[:, 0].max() for P in PS.values()); y1 = max(P[:, 1].max() for P in PS.values())
nx = int((x1 - x0) / RES) + 1; ny = int((y1 - y0) / RES) + 1
print("\ngrid %d x %d  (x %.0f-%.0f, y %.0f-%.0f)" % (nx, ny, x0, x1, y0, y1))

def grid(P):
    gx = ((P[:, 0] - x0) / RES).astype(int); gy = ((P[:, 1] - y0) / RES).astype(int)
    m = (gx >= 0) & (gx < nx) & (gy >= 0) & (gy < ny)
    acc = np.zeros(nx * ny); cnt = np.zeros(nx * ny)
    flat = gy[m] * nx + gx[m]
    np.add.at(acc, flat, P[m, 2]); np.add.at(cnt, flat, 1)
    out = np.full(nx * ny, np.nan); ok = cnt > 0; out[ok] = acc[ok] / cnt[ok]
    return out.reshape(ny, nx)

G = {k: grid(P) for k, P in PS.items()}
for k in sorted(G):
    print("  %s gridded: %d cells" % (k, int(np.isfinite(G[k]).sum())))

REF = "2018" if "2018" in G else max(G, key=lambda k: np.isfinite(G[k]).sum())
offsets = {REF: 0.0}
print("\nvertical harmonisation (median difference vs %s):" % REF)
for k in sorted(G):
    if k == REF: continue
    both = np.isfinite(G[k]) & np.isfinite(G[REF])
    if both.sum() < 500:
        offsets[k] = 0.0
        print("  %s: only %d shared cells - no shift" % (k, int(both.sum())))
        continue
    off = float(np.median((G[REF] - G[k])[both]))
    sd = float(np.std((G[REF] - G[k])[both]))
    offsets[k] = off
    print("  %s: %+.3f m (sd %.3f) over %d shared cells -> shifted" % (k, off, sd, int(both.sum())))
for k in G:
    G[k] = G[k] + offsets[k]

dem = np.full((ny, nx), np.nan, dtype=float)
for k in ["2006", "2012", "2018"]:          # later (better) surveys overwrite earlier
    if k in G:
        dem = np.where(np.isfinite(G[k]), G[k], dem)
print("\nmerged coverage: %.1f%% of cells" % (100 * np.isfinite(dem).mean()))
np.savez_compressed("lidar_dem.npz", dem=dem.astype(np.float32), x0=x0, y0=y0, res=RES)
json.dump({"reference_survey": REF, "offsets_m": offsets}, open("dem_datum.json", "w"))

SX, SY = 340630.2, 4319903.7
jx = int(round((SX - x0) / RES)); jy = int(round((SY - y0) / RES))
w = dem[jy - 3:jy + 4, jx - 3:jx + 4]
z0 = float(np.nanmedian(w))
print("site cell %.2f m | 7x7 median %.2f m (valid %d/49)" % (dem[jy, jx], z0, np.isfinite(w).sum()))
json.dump({"z0": z0, "cell": float(dem[jy, jx])}, open("site_z.json", "w"))
