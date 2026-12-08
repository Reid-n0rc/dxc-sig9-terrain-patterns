"""Apply Average-Gain-Test normalization to every raw pattern grid (in place,
with raw_*.npz backups) and compute true ground efficiency per band/config."""
import numpy as np, json, shutil, os, glob

from provenance import stamp
AGT = json.load(open("agt.json"))
if glob.glob("raw_*.npz"): raise SystemExit("raw_*.npz present: grids are already normalised. Delete them only after re-solving.")
def c(tag): return 10 * np.log10(AGT[tag])

def avg_gain(g):
    th = np.radians(np.arange(90))
    G = 10 ** (g / 10.0)
    return float((G * np.sin(th)[:, None]).sum() * np.radians(1) * np.radians(1) / (4 * np.pi))

bands = ["80", "40", "30", "20", "17", "15", "12", "10", "6"]

# ---- patterns_final (as-built, normal model): t/v/h per band ----
if not os.path.exists("raw_patterns_final.npz"):
    shutil.copy("patterns_final.npz", "raw_patterns_final.npz")
P = dict(np.load("raw_patterns_final.npz"))
eff = {}
for b in bands:
    off = c("ab" + b)
    eff.setdefault(b, {})["ab"] = round(avg_gain(P["t" + b]) / AGT["ab" + b], 3)
    for p in "tvh": P[p + b] = P[p + b] - off
np.savez("patterns_final.npz", **P); stamp("patterns_final.npz", inputs=["agt.json"], keep=True)

# ---- stock_grids ----
if not os.path.exists("raw_stock_grids.npz"):
    shutil.copy("stock_grids.npz", "raw_stock_grids.npz")
S = dict(np.load("raw_stock_grids.npz"))
for b in S:
    eff.setdefault(b, {})["st"] = round(avg_gain(S[b]) / AGT["st" + b], 3)
    S[b] = S[b] - c("st" + b)
np.savez("stock_grids.npz", **S); stamp("stock_grids.npz", inputs=["agt.json"], keep=True)

# ---- mesa_grids ----
if not os.path.exists("raw_mesa_grids.npz"):
    shutil.copy("mesa_grids.npz", "raw_mesa_grids.npz")
M = dict(np.load("raw_mesa_grids.npz"))
for k in M:
    cfg, b = k.split("_")          # ab_80 / st_40
    M[k] = M[k] - c(("Mab" if cfg == "ab" else "Mst") + b)
np.savez("mesa_grids.npz", **M); stamp("mesa_grids.npz", inputs=["agt.json"], keep=True)

# ---- sg230_grids: wA80n -> wA80, wA80m -> MwA80 ----
if not os.path.exists("raw_sg230_grids.npz"):
    shutil.copy("sg230_grids.npz", "raw_sg230_grids.npz")
W = dict(np.load("raw_sg230_grids.npz"))
weff = {}
for k in W:
    base = k[:-1]                   # strip n/m
    tag = ("M" if k.endswith("m") else "") + base
    if k.endswith("n"):
        weff[base] = round(avg_gain(W[k]) / AGT[base], 3)
    W[k] = W[k] - c(tag)
np.savez("sg230_grids.npz", **W); stamp("sg230_grids.npz", inputs=["agt.json"], keep=True)

json.dump(dict(bands=eff, wires=weff, agt_db={k: round(10*np.log10(v), 2) for k, v in AGT.items()}),
          open("efficiency.json", "w"), indent=1)
print("ground efficiency (avg real-ground gain / avg PEC gain):")
print("band   as-built   stock")
for b in bands:
    e = eff[b]
    print("%3sm    %4.0f%%     %s" % (b, e["ab"]*100, ("%4.0f%%" % (e["st"]*100)) if "st" in e else "  -"))
print("wires:", weff)
