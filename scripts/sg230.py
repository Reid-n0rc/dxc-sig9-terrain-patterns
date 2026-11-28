"""Stock-DXC alternative for low bands: SG-230 autotuner + wire, two candidates,
80 m and 160 m CW, normal + mesa variants, spliced like the main patterns."""
import math, re, json, numpy as np
from model2 import run, getZ, segs
from mesa import mesa_deck, parse_grid

RW = 0.0008

def wire_deck(f, path, mesa=False):
    """path: list of (x,y,z) points; feed at first segment (ground wire 0->plate)."""
    L = ["CM SG-230 end-fed wire @ %.3f MHz" % f, "CE"]
    W = [((0, 0, 0), (0, 0, 0.35), 0.35, 0.005)]
    prev = (0, 0, 0.35)
    for p in path:
        d = math.dist(prev, p)
        W.append((prev, p, d, RW))
        prev = p
    for i, (p0, p1, ln, rr) in enumerate(W, 1):
        ns = 1 if i == 1 else segs(ln, f)
        L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f" %
                 (i, ns, p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], rr))
    L += ["GE 1", "EK 0", "GN 0 8 0 0 13.0 0.008 10.0 0.0008",
          "EX 0 1 1 0 1.0 0.0", "FR 0 1 0 0 %.4f 0" % f,
          "RP 0 90 72 1000 0.0 0.0 1.0 5.0", "EN"]
    txt = "\n".join(L) + "\n"
    return mesa_deck(txt, f) if mesa else txt

def bu(b): r = math.radians(b); return (math.sin(r), math.cos(r))

# Feed at the NW lot corner (60 ft tree there); SG-230 with its own 8x10m ground radials.
# Candidate A: "tree L" — 16 m up the 60 ft tree, 22 m horizontal at az 30 along the back tree line
ux, uy = bu(30)
A = [(0.3 * ux, 0.3 * uy, 16.0), (0.3 * ux + 22 * ux, 0.3 * uy + 22 * uy, 16.0)]
# Candidate B: "over the house" — up 16 m, then 36 m sloping to 9 m at a front-yard tree (az 118 from NW corner)
ux2, uy2 = bu(118)
B = [(0.3 * ux2, 0.3 * uy2, 16.0), (0.3 * ux2 + 36 * ux2, 0.3 * uy2 + 36 * uy2, 9.0)]

OUT = {}
for name, path in [("A", A), ("B", B)]:
    for band, f in [("80", 3.525), ("160", 1.820)]:
        for m in [False, True]:
            tag = f"w{name}{band}{'m' if m else 'n'}"
            txt = run(tag, wire_deck(f, path, mesa=m))
            r, x = getZ(txt)
            OUT[tag] = parse_grid(txt)
            print("%6s  Z=%8.1f%+9.1fj" % (tag, r, x))
np.savez("sg230_grids.npz", **OUT)
print("saved sg230_grids.npz")
