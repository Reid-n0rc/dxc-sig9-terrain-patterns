"""Audit every spliced grid for seam artifacts: compare azimuthal jumps at the
blend boundaries against the same grid's typical (non-seam) azimuthal gradients."""
import numpy as np

R = dict(np.load("refined.npz"))
D = dict(np.load("doublet_refined.npz"))
GRIDS = {("asbuilt", k.split("_")[1]): v for k, v in R.items() if k.startswith("ab_")}
GRIDS.update({("stock", k.split("_")[1]): v for k, v in R.items() if k.startswith("st_")})
GRIDS.update({("doublet", k.split("_")[1]): v for k, v in D.items() if k.startswith("db_")})
GRIDS.update({("T-mode", k.split("_")[1]): v for k, v in D.items() if k.startswith("tm_")})

# seam azimuth bins (edges of the bluff arc blend 260-280 & 30-50, south blend 70-90 & 170-190)
SEAM_AZ = set()
for lo, hi in [(255, 285), (25, 55), (65, 95), (165, 195)]:
    for a in range(lo, hi + 1, 5): SEAM_AZ.add((a % 360) // 5)

bad = 0
print("%-10s %4s | worst seam jump (dB@el,az) | typ. non-seam p95 | verdict" % ("config", "band"))
for (cfg, b), g in sorted(GRIDS.items()):
    el_mask = np.arange(90) <= 70            # audit where the pattern matters
    gm = np.clip(g, -30, None)
    dj = np.abs(np.diff(np.hstack([gm, gm[:, :1]]), axis=1))[el_mask]   # az jumps
    az_idx = np.arange(72)
    seam_cols = np.array([i in SEAM_AZ for i in az_idx])
    seam_j = dj[:, seam_cols]; rest_j = dj[:, ~seam_cols]
    # ignore jumps where gain is in the noise floor
    lvl = np.clip(g, -30, None)[el_mask]
    lvl_pair = np.maximum(lvl, np.roll(lvl, -1, axis=1))
    seam_lv = lvl_pair[:, seam_cols]
    seam_j = np.where(seam_lv > -18, seam_j, 0)
    p95 = float(np.percentile(rest_j[lvl_pair[:, ~seam_cols] > -18], 95)) if (lvl_pair[:, ~seam_cols] > -18).any() else 0.1
    wi = np.unravel_index(np.argmax(seam_j), seam_j.shape)
    wj = float(seam_j[wi])
    el_at = int(np.arange(90)[el_mask][wi[0]])
    az_at = int(az_idx[seam_cols][wi[1]] * 5)
    flag = "SEAM?" if (wj > 3.0 and wj > 2.5 * p95) else "ok"
    if flag != "ok": bad += 1
    print("%-10s %4s |   %5.2f dB @ el %2d az %3d  |      %4.2f dB     | %s" % (cfg, b, wj, el_at, az_at, p95, flag))
print("\nflagged:", bad)
# elevation-direction check at seam azimuths (kinks from taper/knife-edge)
print("\nelevation-direction max 2nd-difference at seam azimuths (kink detector, dB):")
for (cfg, b), g in sorted(GRIDS.items()):
    gg = np.clip(g, -30, None)
    d2 = np.abs(np.diff(gg, n=2, axis=0))[:69]
    worst = float(d2[:, list(SEAM_AZ)].max())
    print("%-10s %4s : %.2f" % (cfg, b, worst))
