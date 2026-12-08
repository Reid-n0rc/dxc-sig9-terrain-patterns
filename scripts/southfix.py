"""Southern-rise correction (elevation-tapered): re-solve the flat-top at the
reduced effective height (9.5 m) and splice into az 70-190 for all doublet bands."""
import numpy as np, re, math
from model2 import run, segs
import doublet
from doublet import parse_grid, avg_gain, to_pec, tocomp, Jk, welev

B = math.radians(126.4); ux, uy = math.sin(B), math.cos(B)
LD = 10.30; HS = 9.5
T = np.load("terrain_profiles.npz")
AZT, hor, dhor = T["az"], T["hor_s"], T["dhor_s"]
els = np.arange(90)

def deck(f, H):
    h = LD/2; ns = segs(LD, f, per=21) | 1
    L = ["CM doublet south-variant", "CE",
         "GW 1 %d %.4f %.4f %.4f %.4f %.4f %.4f 0.0008" % (ns, -h*ux, -h*uy, H, h*ux, h*uy, H),
         "GE 1", "EK 0", "GN 0 0 0 0 13.0 0.008",
         "EX 0 1 %d 0 1.0 0.0" % ((ns+1)//2),
         "FR 0 1 0 0 %.4f 0" % f, "RP 0 90 360 1000 0.0 0.0 1.0 1.0", "EN"]
    return "\n".join(L) + "\n"

from terrain_w import w_rise, kedge

def decks(): return {b: deck(f, HS) for b, f in doublet.DBANDS}

if __name__ == "__main__":
    D = doublet.main()
    print("band  SA10 before -> after")
    for b, f in [("40",7.025),("30",10.110),("20",14.025),("17",18.080),("15",21.025),("10",28.025)]:
        lam = 299.792458 / f
        WS = w_rise(15.0, lam); K = kedge(lam)
        dk = deck(f, HS)
        g = parse_grid(run("ds" + b, dk))
        a = avg_gain(parse_grid(run("agts", to_pec(dk))))
        gs = tocomp(g - 10 * np.log10(a))
        base = D["db_" + b]
        ref = np.array(base)
        for ia in range(360):
            az = ia
            south = gs[:, ia] - K[:, ia]
            we = WS[:, ia]
            ref[:, ia] = we * south + (1 - we) * base[:, ia]
        print("%4s  %5.1f -> %5.1f" % (b, base[10, 150], ref[10, 150]))
        D["db_" + b] = ref
    np.savez("doublet_refined.npz", **D)
    from provenance import stamp; stamp("doublet_refined.npz", decks=dict(db=doublet.decks(), south=decks()), inputs=["terrain_profiles.npz"])
    np.save("dip20_refined.npy", D["db_20"])
    print("south fix applied with elevation taper")
