"""Per-band CSV copies of the as-built and stock grids (1 deg elevation x 5 deg azimuth)."""
import numpy as np
R = np.load("refined.npz")
for cfg, name, src in [("ab", "asbuilt", "corrected.npz"), ("st", "stock", "stock_corrected.npz")]:
    C = np.load(src)
    for k in [k for k in R.files if k.startswith(cfg)]:
        b = k.split("_")[1]
        for kind, g in [("terrain", R[k]), ("flat", C[b + "_flat"])]:
            with open("%s_%sm_%s.csv" % (name, b, kind), "w", newline="\n") as fh:
                fh.write("el_deg," + ",".join("az%d" % a for a in range(0, 360, 5)) + "\n")
                for e in range(90): fh.write("%d," % e + ",".join("%.2f" % v for v in g[e, ::5]) + "\n")
print("wrote CSVs")
