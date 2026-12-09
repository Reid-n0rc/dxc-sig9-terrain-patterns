"""Stock-DXC alternative for low bands: SG-230 autotuner + wire, two candidates,
80 m and 160 m CW, over local ground and over the lower bluff ground, spliced like the main patterns."""
import math, re, json, numpy as np
from model2 import run, getZ, segs, NFEED, G, radials, ground
from mesa import bluff, parse_grid

RW = 0.0008

def wire_deck(f, path):
    """path: list of (x,y,z) points; feed at first segment, from the tuner's own 8 radials."""
    h = G["hr"]; R = radials(f, 0.0, 8, RW); L = ["CM SG-230 end-fed wire @ %.3f MHz" % f, "CM RADIALS %d %d" % (len(path) + 2, len(path) + 1 + len(R)), "CE"]
    W = [((0, 0, h), (0, 0, 0.35 + h), 0.35, RW)]
    prev = (0, 0, 0.35 + h)
    for p in path:
        d = math.dist(prev, p)
        W.append((prev, p, d, RW))
        prev = p
    for i, (p0, p1, ln, rr) in enumerate(W, 1):
        ns = NFEED if i == 1 else segs(ln, f)
        L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f" %
                 (i, ns, p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], rr))
    for i, (a, b, n, r) in enumerate(R, len(W) + 1): L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f" % (i, n, a[0], a[1], h, b[0], b[1], h, r))
    L += ground()[0] + [ground()[1],
          "EX 0 1 1 0 1.0 0.0", "FR 0 1 0 0 %.4f 0" % f,
          "RP 0 90 360 1000 0.0 0.0 1.0 1.0", "EN"]
    return "\n".join(L) + "\n"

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

def decks(): return {"w%s%s" % (n, b): wire_deck(f, p) for n, p in WIRES for b, f in FREQS}

if __name__ == "__main__":
    from provenance import stamp
    OUT = {}; Z = {}; D = decks()
    for tag, dk in D.items():       # n = local ground, m = ground DH m lower
        txt = run(tag, dk); Z[tag[1:]] = getZ(txt); OUT[tag + "n"] = parse_grid(txt); OUT[tag + "m"] = bluff(dk, txt)
        print("%6s  Z=%8.1f%+9.1fj" % ((tag,) + Z[tag[1:]]))
    np.savez("sg230_grids.npz", **OUT); stamp("sg230_grids.npz", decks=D)
    json.dump(Z, open("sg230_z.json", "w"), indent=1)
    print("saved sg230_grids.npz")
