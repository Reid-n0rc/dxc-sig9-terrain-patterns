"""Ladder-line doublet study: 10.3 m flat-top at 15 m (T1-T3 span, axis az 126).
Differential mode (doublet) on 40/30/17/15/10 m; strapped T-mode (ladder line
as 15 m vertical + flat-top hat) on 160/80 m. Full AGT + terrain + bluff pipeline."""
import numpy as np, re, json, math
from model2 import run, segs, NFEED
import mesa

def parse_grid(txt):
    g = np.full((90,360), -99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+", txt, re.M):
        it = int(round(float(mm.group(1)))); ip = int(round(float(mm.group(2))))
        if 0 <= it < 90 and 0 <= ip < 360: g[it,ip] = float(mm.group(5))
    return g
def getZ2(txt):
    m = re.search(r"ANTENNA INPUT PARAMETERS.*?\n(?:.*\n){3}\s*\d+\s+\d+\s+(.*)", txt)
    n = re.findall(r"-?\d\.\d+E[+-]\d+", m.group(1))
    return float(n[4]), float(n[5])
def avg_gain(g):
    th = np.radians(np.arange(90)); G = 10**(g/10.0)
    return float((G*np.sin(th)[:,None]).sum()*np.radians(1)*np.radians(1)/(4*np.pi))
def to_pec(t): return re.sub(r"^GN .*$", "GN 1", t, flags=re.M)

B = math.radians(126.4); ux, uy = math.sin(B), math.cos(B)
H = 15.0; LD = 10.30

def doublet_deck(f, mesa_=False):
    h = LD/2; ns = segs(LD, f, per=21) | 1
    L = ["CM doublet 10.3m @15m","CE",
         "GW 1 %d %.4f %.4f %.4f %.4f %.4f %.4f 0.0008" % (ns,-h*ux,-h*uy,H,h*ux,h*uy,H),
         "GE 1","EK 0","GN 0 0 0 0 13.0 0.008",
         "EX 0 1 %d 0 1.0 0.0" % ((ns+1)//2),
         "FR 0 1 0 0 %.4f 0" % f,"RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    t = "\n".join(L)+"\n"
    return mesa.mesa_deck(t, f) if mesa_ else t

def tmode_deck(f, mesa_=False):
    h = LD/2
    nv = segs(H, f); nh = segs(h, f)
    L = ["CM T-mode: ladder as 15m vertical + 10.3m hat","CE",
         "GW 1 %d 0 0 0 0 0 0.35 0.0012" % NFEED,
         "GW 2 %d 0 0 0.35 0 0 %.2f 0.0012" % (nv, H),
         "GW 3 %d 0 0 %.2f %.4f %.4f %.2f 0.0008" % (nh, H, h*ux, h*uy, H),
         "GW 4 %d 0 0 %.2f %.4f %.4f %.2f 0.0008" % (nh, H, -h*ux, -h*uy, H),
         "GE 1","EK 0","GN 0 8 0 0 13.0 0.008 10.0 0.0008",
         "EX 0 1 1 0 1.0 0.0",
         "FR 0 1 0 0 %.4f 0" % f,"RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    t = "\n".join(L)+"\n"
    return mesa.mesa_deck(t, f) if mesa_ else t

# terrain machinery
T = np.load("terrain_profiles.npz")
AZT,R,prof,hor,dhor,z0 = T["az"],T["r"],T["prof"],T["hor"],T["dhor"],float(T["z0"])
msk = R<=500
slope = np.degrees(np.arctan((prof[:,msk]-z0)@R[msk]/(R[msk]@R[msk])))
shift = np.clip(-slope,0,3.0); els = np.arange(90)
def _shift360(sh72):
    """interpolate the 5-deg downslope tilt credit onto 1-deg bins and smooth,
    so it cannot introduce azimuthal steps (it is a smooth terrain quantity)."""
    import numpy as _np
    f = _np.arange(360) / 5.0
    i0 = _np.floor(f).astype(int) % 72; i1 = (i0 + 1) % 72; w = f - _np.floor(f)
    out = (1 - w) * sh72[i0] + w * sh72[i1]
    k = _np.exp(-0.5 * (_np.arange(-10, 11) / 3.5) ** 2); k /= k.sum()
    return _np.convolve(_np.concatenate([out[-10:], out, out[:10]]), k, mode="valid")
shift = _shift360(shift)
def tocomp(g):
    o = np.full((90,360),-99.)
    for it in range(90):
        e = min(90-it,89)
        for ip in range(360): o[e,(90-ip)%360] = g[it,ip]
    return o
def Jk(nu):
    Lo = np.zeros_like(nu); mm = nu>-0.78
    Lo[mm] = 6.9+20*np.log10(np.sqrt((nu[mm]-0.1)**2+1)+nu[mm]-0.1)
    return np.clip(Lo,0,25)
def welev(e):
    w = np.ones_like(e, dtype=float)
    w[e > 35] = np.clip((65 - e[e > 35]) / 30.0, 0, 1)
    return w
from terrain_w import w_mesa, kedge
def pipeline(tag, deckfn, f, h_eff=15.0):
    lam = 299.792458/f
    WM = w_mesa(h_eff, lam); K = kedge(lam)
    gs = {}
    zres = None
    for m_ in [False, True]:
        dk = deckfn(f, m_)
        txt = run(tag+("m" if m_ else "n"), dk)
        if not m_: zres = getZ2(txt)
        g = parse_grid(txt)
        a = avg_gain(parse_grid(run("agtq", to_pec(dk))))
        print("  AGT %s%s %.3f" % (tag, "m" if m_ else "n", a))
        if not 0.9 <= a <= 1.1: raise RuntimeError("average gain %.3f out of range: %s" % (a, tag))
        gs["m" if m_ else "n"] = g - 10*np.log10(a)
    gn = tocomp(gs["n"]); gm = tocomp(gs["m"])
    ref = np.empty((90,360))
    for ia in range(360):
        base = np.interp(np.clip(els+shift[ia],0,89), els, gn[:,ia]) - K[:, ia]
        mk = gm[:,ia] - K[:, ia]; w = WM[:, ia]
        ref[:,ia] = w*mk + (1-w)*base
    return ref, zres

DBANDS = [("40",7.025),("30",10.110),("20",14.025),("17",18.080),("15",21.025),("10",28.025)]
TBANDS = [("80",3.525),("160",1.820)]
def decks():
    d = {"db%s%s" % (b, m): doublet_deck(f, m) for b, f in DBANDS for m in (False, True)}
    d.update({"tm%s%s" % (b, m): tmode_deck(f, m) for b, f in TBANDS for m in (False, True)})
    return d

def main():
    """solve both modes; southfix.py calls this, then applies the southern rise"""
    OUT = {}; Z = {}
    print("mode  Z at antenna feed     EU10  EU5   JA10  SA10  VK10 | peak@el")
    for pre, fn, bands, h in [("db", doublet_deck, DBANDS, 15.0), ("tm", tmode_deck, TBANDS, 8.0)]:
        for b, f in bands:
            k = pre + "_" + b
            ref, z = pipeline(pre + b, fn, f, h_eff=h); OUT[k] = ref; Z[k] = z
            pk = np.unravel_index(np.argmax(ref), ref.shape)
            print("%-7s %8.1f%+9.1fj  %5.1f %5.1f %5.1f %5.1f %5.1f | %.1f@%d" % (
                k, z[0], z[1], ref[10,40], ref[5,40], ref[10,325], ref[10,150], ref[10,250], ref[pk], pk[0]))
    json.dump(Z, open("doublet_z.json", "w"), indent=1)
    return OUT

if __name__ == "__main__": raise SystemExit("run southfix.py: it solves the doublet, then applies the southern rise")
