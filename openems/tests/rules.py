"""Outside-height rules for the far-field step, tested on the saved real-terrain fields: which gives gains independent of mesh angle?
 A  mean terrain 60-150 m out (production)       B  45-60 m        C  30-60 m
 D  reflection zone, as NEC's terrain step (terrain_w.py): d = max(h/tan(el), lambda/(4 sin^2 el)), mean terrain over 0.5d..1.5d,
    kept outside the box (at least 60-90 m), from the 10 km profiles. h = 4 m as there. Depends on direction, elevation and frequency.
No new solves. Usage: rules.py  -> rules.json"""
import _paths
import json, sys, numpy as np, openems_model as om
from concurrent.futures import ProcessPoolExecutor
EL = (5, 10, 20, 30, 45, 60); DIR = range(0, 360, 45); T = np.load("terrain_profiles.npz"); PR = (np.roll(T["prof"], 1, 0) + T["prof"] + np.roll(T["prof"], -1, 0)) / 3; RR = T["r"].astype(float); Z0 = float(T["z0"])
def zone(comp, el, lam, h=4.):
    e = np.radians(el); d = max(h / np.tan(e), lam / (4 * np.sin(e) ** 2)); lo = float(np.clip(.5 * d, 60, 2000)); hi = float(np.clip(1.5 * d, 90, 3000)); m = (RR >= lo) & (RR <= hi)
    f = (comp % 360) / 5.; i = int(f) % 72; w = f - int(f); p = (1 - w) * PR[i] + w * PR[(i + 1) % 72]; return float(p[m].mean() - Z0), lo, hi
def job(a):
    b, i = a; G = om.Ground(True, "../terr.npz"); D = {p: om.load("runs/site_%s_s%s" % (b, t), i) for p, t in ((0., "0"), (22.5, "225"), (45., "450"))}; lam = 299792458. / next(iter(D.values()))["f"]; out = {}
    for nm in "ABCD":
        g = np.zeros((len(DIR), len(EL), 3)); H = np.zeros((len(DIR), len(EL)))
        for j, L in enumerate(DIR):
            for k, e in enumerate(EL):
                z = {"A": lambda: G.outside(L + G.bearing), "B": lambda: G.outside(L + G.bearing, 45, 60), "C": lambda: G.outside(L + G.bearing, 30, 60), "D": lambda: zone(L + G.bearing, e, lam)[0]}[nm](); H[j, k] = z
                g[j, k] = [om.gain(d, e, L - p, z) for p, d in D.items()]
        out[nm] = dict(gain=g.tolist(), height=H.tolist())
    return b, i, lam, out
if __name__ == "__main__":
    G = om.Ground(True, "../terr.npz"); print("profile check, height 60-150 m out toward the leg: terr.npz %.2f, profiles %.2f" % (G.outside(G.bearing), np.mean([zone(G.bearing, 3, 1.)[0]])), "zone at 10 deg, 12 m wavelength:", zone(G.bearing, 10, 12.), flush=True)
    J = [(b, i) for b in sys.argv[1:] for i in range(3)]; O = json.load(open("rules.json")) if __import__("os").path.exists("rules.json") else {}
    with ProcessPoolExecutor(4) as p:
        for b, i, lam, out in p.map(job, J):
            O["%s_%d" % (b, i)] = dict(MHz=299.792458 / lam, **out); json.dump(O, open("rules.json", "w"))
            for nm in "ABCD": s = np.ptp(out[nm]["gain"], 2); print("%s %.1f MHz rule %s: largest spread at 5/10/20/30/45/60 deg %s | gain toward the leg at 10 deg %.2f (height %.1f m)" % (b, 299.792458 / lam, nm, np.round(s.max(0), 2), np.mean(out[nm]["gain"][0][1]), out[nm]["height"][0][1]), flush=True)
