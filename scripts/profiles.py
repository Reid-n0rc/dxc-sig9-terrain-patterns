import numpy as np, rasterio
from pyproj import Transformer
SX, SY = 340630.2, 4319903.7   # UTM 15N
SLAT, SLON = 39.013654, -94.840761
d = np.load("lidar_dem.npz")
dem, x0, y0, res = d["dem"], float(d["x0"]), float(d["y0"]), float(d["res"])
from scipy.ndimage import distance_transform_edt as _edt
_valid = np.isfinite(dem)
_dist, _idx = _edt(~_valid, return_distances=True, return_indices=True)
demfill = dem[tuple(_idx)]          # nearest real LiDAR post
fillm = _dist * res                 # how far that post is, in metres
MAXFILL = 20.0                      # beyond this, trust the 30 m DEM instead
ny, nx = dem.shape
src = rasterio.open("usgs1_n40w095.tif")
src_s = rasterio.open("usgs1_n39w095.tif")
t_inv = Transformer.from_crs("EPSG:26915", src.crs, always_xy=True)

AZ = np.arange(0,360,5)              # compass bearings
R  = np.concatenate([np.arange(30,1000,10), np.arange(1000,10000,30)])
prof = np.zeros((len(AZ), len(R)), np.float32)
srcband = src.read(1)
srcband_s = src_s.read(1)
def usgs_at(xs, ys):
    lon, lat = t_inv.transform(xs, ys)
    import numpy as _np
    lon = _np.atleast_1d(lon); lat = _np.atleast_1d(lat)
    out = _np.empty(len(lon), dtype=srcband.dtype)
    north = lat >= 39.0
    for mask, sb, tr in [(north, srcband, src.transform), (~north, srcband_s, src_s.transform)]:
        if mask.any():
            rows, cols = rasterio.transform.rowcol(tr, lon[mask], lat[mask])
            rows = _np.clip(_np.atleast_1d(rows), 0, sb.shape[0]-1)
            cols = _np.clip(_np.atleast_1d(cols), 0, sb.shape[1]-1)
            out[mask] = sb[rows, cols]
    return out
nl = 0
for i, az in enumerate(AZ):
    ux, uy = np.sin(np.radians(az)), np.cos(np.radians(az))
    xs = SX + R*ux; ys = SY + R*uy
    ix = ((xs-x0)/res).astype(int); iy = ((ys-y0)/res).astype(int)
    inside = (ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
    z = np.full(len(R), np.nan, np.float32)
    zi = np.full(len(R), np.nan, np.float32)
    ok = inside.copy()
    usable = inside.copy()
    usable[inside] = fillm[iy[inside], ix[inside]] <= MAXFILL
    zi[usable] = demfill[iy[usable], ix[usable]]
    z = np.where(np.isfinite(zi), zi, np.nan)
    miss = ~np.isfinite(z)
    if miss.any(): z[miss] = usgs_at(xs[miss], ys[miss])
    nl += usable.sum()
    prof[i] = z
# site elevation from lidar
import json as _json
z0 = float(_json.load(open("site_z.json"))["z0"])
# horizon angle per azimuth (antenna current center ~ few m; use 2m ref height)
href = 2.0
ang = np.degrees(np.arctan2(prof - (z0+href), R[None,:]))  # ignore earth curvature (<0.07deg at 10km... include)
curv = np.degrees(R/ (2*6371000*4/3.))   # 4/3 earth radius refraction
ang = ang - curv[None,:]
hor = ang.max(axis=1)
dhor = R[np.argmax(ang, axis=1)]
# 3-bin azimuth smoothing (geometric mean for distance); all later steps use these
_s3 = lambda a: (np.roll(a, 1) + a + np.roll(a, -1)) / 3
hor_s = _s3(hor); dhor_s = np.exp(_s3(np.log(dhor)))
np.savez("terrain_profiles.npz", az=AZ, r=R, prof=prof, hor=hor, dhor=dhor, z0=z0, hor_s=hor_s, dhor_s=dhor_s)
print("lidar hits fraction: %.2f" % (nl/(len(AZ)*len(R))))
for i in range(0, 72, 4):
    print("az %3d  horizon %+5.2f deg  at %5.0f m   (terrain z there %.0f m)" %
          (AZ[i], hor[i], dhor[i], prof[i, np.argmax(ang[i])]))
print("site z0 = %.1f m;  max horizon %.2f deg @ az %d" % (z0, hor.max(), AZ[np.argmax(hor)]))
