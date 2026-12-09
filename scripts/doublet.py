"""Ladder-line doublet study: 10.3 m flat-top at 15 m (T1-T3 span, axis az 126).
Differential mode (doublet) on 40/30/17/15/10 m; strapped T-mode (ladder line
as 15 m vertical + flat-top hat) on 160/80 m. Full AGT + terrain + bluff pipeline."""
import json, math, numpy as np
from model2 import segs, NFEED, G, RW, radials, ground
from pipeline import solve, combine

B = math.radians(126.4); ux, uy = math.sin(B), math.cos(B)
H = 15.0; LD = 10.30

def doublet_deck(f):
    h = LD/2; ns = segs(LD, f, per=21) | 1
    L = ["CM doublet 10.3m @15m","CE",
         "GW 1 %d %.4f %.4f %.4f %.4f %.4f %.4f 0.0008" % (ns,-h*ux,-h*uy,H,h*ux,h*uy,H),
         *ground()[0],ground()[1],
         "EX 0 1 %d 0 1.0 0.0" % ((ns+1)//2),
         "FR 0 1 0 0 %.4f 0" % f,"RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    return "\n".join(L)+"\n"

def tmode_deck(f):
    h = LD/2
    nv = segs(H, f); nh = segs(h, f); r = G["hr"]; R = radials(f, 0.0, 8, RW)     # the SG-230's own 8 radials
    L = ["CM T-mode: ladder as 15m vertical + 10.3m hat","CM RADIALS 5 %d" % (4 + len(R)),"CE",
         "GW 1 %d 0 0 %.4f 0 0 %.4f 0.0012" % (NFEED, r, .35 + r),
         "GW 2 %d 0 0 %.4f 0 0 %.4f 0.0012" % (nv, .35 + r, H),
         "GW 3 %d 0 0 %.4f %.4f %.4f %.4f 0.0008" % (nh, H, h*ux, h*uy, H),
         "GW 4 %d 0 0 %.4f %.4f %.4f %.4f 0.0008" % (nh, H, -h*ux, -h*uy, H),
         *["GW %d %d %.5f %.5f %.5f %.5f %.5f %.5f %.5f" % (i, n, a[0], a[1], r, b[0], b[1], r, w) for i, (a, b, n, w) in enumerate(R, 5)],
         *ground()[0],ground()[1],
         "EX 0 1 1 0 1.0 0.0",
         "FR 0 1 0 0 %.4f 0" % f,"RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    return "\n".join(L)+"\n"

DBANDS = [("40",7.025),("30",10.110),("20",14.025),("17",18.080),("15",21.025),("10",28.025)]
TBANDS = [("80",3.525),("160",1.820)]
def decks():
    return {**{"db" + b: doublet_deck(f) for b, f in DBANDS}, **{"tm" + b: tmode_deck(f) for b, f in TBANDS}}

def main():
    """solve both modes; southfix.py calls this, then applies the southern rise"""
    OUT = {}; Z = {}
    print("mode  Z at antenna feed     EU10  EU5   JA10  SA10  VK10 | peak@el")
    for pre, fn, bands, h in [("db", doublet_deck, DBANDS, 15.0), ("tm", tmode_deck, TBANDS, 8.0)]:
        for b, f in bands:
            k = pre + "_" + b
            gn, gm, zc = solve(pre + b, fn(f)); z = (zc.real, zc.imag)
            ref = combine(gn, gm, f, h); OUT[k] = ref; Z[k] = z
            pk = np.unravel_index(np.argmax(ref), ref.shape)
            print("%-7s %8.1f%+9.1fj  %5.1f %5.1f %5.1f %5.1f %5.1f | %.1f@%d" % (
                k, z[0], z[1], ref[10,40], ref[5,40], ref[10,325], ref[10,150], ref[10,250], ref[pk], pk[0]))
    json.dump(Z, open("doublet_z.json", "w"), indent=1)
    return OUT

if __name__ == "__main__": raise SystemExit("run southfix.py: it solves the doublet, then applies the southern rise")
