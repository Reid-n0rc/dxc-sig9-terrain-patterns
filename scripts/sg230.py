"""Stock-DXC alternative for low bands: SG-230 autotuner + wire, two candidates,
80 m and 160 m CW, normal + mesa variants, spliced like the main patterns."""
import math, re, json, numpy as np
from model2 import run, getZ, segs, NFEED
from mesa import mesa_deck, parse_grid

RW = 0.0008

def wire_deck(f, path, mesa=False):
    """path: list of (x,y,z) points; feed at first segment (ground wire 0->plate)."""
    L = ["CM SG-230 end-fed wire @ %.3f MHz" % f, "CE"]
    W = [((0, 0, 0), (0, 0, 0.35), 0.35, RW)]
    prev = (0, 0, 0.35)
    for p in path:
        d = math.dist(prev, p)
        W.append((prev, p, d, RW))
        prev = p
    for i, (p0, p1, ln, rr) in enumerate(W, 1):
        ns = NFEED if i == 1 else segs(ln, f)
        L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f" %
                 (i, ns, p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], rr))
    L += ["GE 1", "EK 0", "GN 0 8 0 0 13.0 0.008 10.0 0.0008",
          "EX 0 1 1 0 1.0 0.0", "FR 0 1 0 0 %.4f 0" % f,
          "RP 0 90 360 1000 0.0 0.0 1.0 1.0", "EN"]
    txt = "\n".join(L) + "\n"
    return mesa_deck(txt, f) if mesa else txt

def bu(b): r = math.radians(b); return (math.sin(r), math.cos(r))

# Feed at the NW lot corner 60 ft tree; SG-230 with its own 8x10m ground radials.
# Real supports: T1 = NW 60ft (16 m usable); T2 = 40ft due-east up the hill
# (NE corner, 38.8 m away at az 103, 12 m AGL but ground +7 m so top is ASL-level
# with T1); T3 = 60ft front-yard tree (42 m away at az 126, 18 m AGL, ground +8 m).
# These supports are ASSUMED: the tree survey was retracted.
# Candidate A: "rim L east"  — 16 m up T1, 38.8 m span to T2 top (12 m AGL).
ux, uy = bu(103.4)
A = [(0.3 * ux, 0.3 * uy, 16.0), (38.8 * ux, 38.8 * uy, 12.0)]
# Candidate B: "rim to front-yard" — 16 m up T1, 42 m rising span to T3 top (18 m AGL).
ux2, uy2 = bu(126.4)
B = [(0.3 * ux2, 0.3 * uy2, 16.0), (42.0 * ux2, 42.0 * uy2, 18.0)]

# Candidate C: short L - 16 m up T1, then 22 m level on az 30.
ux3, uy3 = bu(30.0)
C = [(0.3 * ux3, 0.3 * uy3, 16.0), (22.0 * ux3, 22.0 * uy3, 16.0)]
WIRES = [("A", A), ("B", B), ("C", C)]
FREQS = [("80", 3.525), ("160", 1.820)]

def decks():
    """w<wire><band>n over local ground, ...m raised on the mesa"""
    return {"w%s%s%s" % (n, b, "m" if m else "n"): wire_deck(f, p, mesa=m)
            for n, p in WIRES for b, f in FREQS for m in (False, True)}

if __name__ == "__main__":
    from provenance import stamp
    OUT = {}; D = decks()
    for tag, dk in D.items():
        txt = run(tag, dk); r, x = getZ(txt); OUT[tag] = parse_grid(txt)
        print("%6s  Z=%8.1f%+9.1fj" % (tag, r, x))
        if tag.endswith("n"): Z = globals().setdefault("ZS", {}); Z[tag[1:-1]] = (r, x)
    np.savez("sg230_grids.npz", **OUT); stamp("sg230_grids.npz", decks=D)
    json.dump(ZS, open("sg230_z.json", "w"), indent=1)
    print("saved sg230_grids.npz")
