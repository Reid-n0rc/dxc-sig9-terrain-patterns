"""How far do the 10-degree gains move if the real antenna differs from the model?
Every assumed or unmeasured quantity is varied over a plausible range, one at a time.
As-built patterns at the other leg bearings are kept in bearing_grids.npz for the charts and the bearing table."""
import glob, json, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
import model2
from model2 import deck, BANDS, SLOT, SPREADERS, spreaders, JOBS, progress
from nol import deck_nol
from pipeline import solve, combine
from provenance import stamp
AZ = {"EU": 40, "JA": 325, "SA": 150, "VK": 250}
# The leg was read once with a phone compass. +-5 degrees is an allowance for its error, not a measured accuracy.
BEARINGS = [model2.B80 + d for d in (-5, -2, 2, 5)]
# group: list of changes. "scale" = every wire longer by that factor, "b80" = leg bearing, "slot" = element order.
CASES = {
 "length":     [dict(scale=.99), dict(scale=1.01), dict(scale=1.02), dict(scale=1.035)],  # the model resonates a few % high
 "bearing":    [dict(b80=b) for b in BEARINGS],                         # turns every wire round the pole too, so stock moves a little
 "order":      [dict(slot="mirror")],                                   # guide drawing seen from below
 "insulation": [dict(er=3.0), dict(er=5.0), dict(a=.00049), dict(a=.00060)],
 "owner_sizes":[dict(spread=SPREADERS["owner"])],              # the owner's estimate: 9 in, then 6 in
 "plate":      [dict(spread=spreaders(inset=.0126)), dict(spread=spreaders(inset=0)), dict(rfeed=.042), dict(gap=.030), dict(gap=.080)],
 "spreader_z": [dict(spread=spreaders((1.5, 3.2, 4.9, 6.2, 8.2))), dict(spread=spreaders((1.5, 3.2, 4.9, 7.5, 8.2))),   # where 40 m starts to converge
                dict(spread=spreaders((1.5, 3.2, 4.9, 7.0, 7.8))), dict(spread=spreaders((1.5, 3.2, 4.9, 7.0, 8.4))),   # top spreader
                dict(zl=4.3), dict(zl=5.5)],                             # where the 80 m wire turns horizontal
 "foldbacks":  [dict(fC=.8), dict(fC=1.2), dict(fL=.85), dict(fL=1.15), dict(fR=.92), dict(fR=1.08),   # the touching pair
                 dict(s40=.0065), dict(s40=.0130), dict(s40b=.0105), dict(s40b=.030), dict(zp=.4), dict(zp=1.2)],
 "pole":       [dict(top=9.0), dict(top=9.2)],
 "radials":    [dict(hr=.010), dict(hr=.050), dict(rr=.0010)],           # NEC can't lay wire on the soil, so height is a modelling choice; wire size is assumed
 "bluff":      [dict(radials_too=True)],                                 # lower the ground under the radials as well: see mesa.py
 "soil":       [dict(eps=5.0, sig=.002), dict(eps=20.0, sig=.030)],
 "mesh":       [dict(refine=.5)]}                                       # numerical check, not a property of the antenna

def one(job):
    cfg, b, f, el, name, ch = job; ch = dict(ch); G0, S0 = dict(model2.G), dict(SLOT)
    s, l = ch.pop("scale", 1.0), ch.pop("b80", model2.B80); model2.REFINE = ch.pop("refine", 1.0); rt = ch.pop("radials_too", False)
    if ch.pop("slot", None): SLOT.update({k: (360 - v) % 360 for k, v in S0.items()})
    model2.G.update(ch); e = {k: v * s for k, v in el.items()}
    try:
        gn, gm, z = solve("sens_" + name, (deck if cfg == "ab" else deck_nol)(f, e, b80=l), rt); g = combine(gn, gm, f)
    finally:
        for q in glob.glob(os.path.join(model2.OUT, "sens_" + name + "*.out")): os.remove(q)      # about 2 GB otherwise
        model2.G.clear(); model2.G.update(G0); SLOT.update(S0); model2.REFINE = 1.0
    return {n: float(g[10, a]) for n, a in AZ.items()}, (np.float32(g) if cfg == "ab" and "_bearing" in name else None)

def bearing_decks():
    el = json.load(open("final_el.json")); return {"%s_%g" % (b, q): deck(f, el, b80=q) for b, f in BANDS for q in BEARINGS}

if __name__ == "__main__":
    EL = {"ab": json.load(open("final_el.json")), "st": json.load(open("stock_el.json"))}; R = np.load("refined.npz"); J = {}
    for cfg in EL:
        for b, f in BANDS:
            if cfg == "st" and b == "80": continue
            k = cfg + "_" + b; J[k, "nominal", 0] = (cfg, b, f, EL[cfg], k + "_nom", {})
            for g, cs in CASES.items():
                for i, c in enumerate(cs): J[k, g, i] = (cfg, b, f, EL[cfg], "%s_%s%d" % (k, g, i), c)
    with ProcessPoolExecutor(JOBS) as px: V = dict(zip(J, progress(px.map(one, J.values()), len(J))))
    BG = {"%s_%g" % (k, BEARINGS[i]): v[1] for (k, g, i), v in V.items() if g == "bearing" and k[:2] == "ab"}; V = {q: v[0] for q, v in V.items()}
    np.savez_compressed("bearing_grids.npz", **BG); stamp("bearing_grids.npz", decks=bearing_decks(), inputs=["final_el.json", "terrain_profiles.npz"])
    res = {}
    for (k, g, i), v in V.items():
        if g == "nominal":
            bad = {n: (round(v[n], 2), round(float(R[k][10, a]), 2)) for n, a in AZ.items() if abs(v[n] - R[k][10, a]) > 0.03}
            if bad: raise SystemExit("nominal case disagrees with refined.npz: %s %s" % (k, bad))
    for k in dict.fromkeys(q[0] for q in V):
        nom = V[k, "nominal", 0]; r = {}
        for g in dict.fromkeys(q[1] for q in V if q[0] == k and q[1] != "nominal"):
            L = [nom] + [V[q] for q in V if q[0] == k and q[1] == g]
            r[g] = {n: [round(min(x[n] for x in L), 1), round(max(x[n] for x in L), 1)] for n in AZ}
        r["all"] = {n: [min(r[g][n][0] for g in r if g != "mesh"), max(r[g][n][1] for g in r if g != "mesh")] for n in AZ}
        res[k] = r; print(k, "EU %.1f JA %.1f" % (nom["EU"], nom["JA"]), {g: (v["EU"], v["JA"]) for g, v in r.items()}, flush=True)
    json.dump(res, open("sensitivity.json", "w"), indent=1)
    stamp("sensitivity.json", inputs=["refined.npz", "final_el.json", "stock_el.json"])
