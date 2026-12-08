"""Gains at the frequency where the model matches best, beside those at the CW frequency.

At chart lengths the model's bands sit up to a few percent away from the real ones. On a narrow band that puts
the CW frequency well off resonance, where neighbouring wires carry more of the current than they would on the
real antenna. The gap between the two answers shows which bands that affects. Nothing is re-cut.
10 m is also solved at 28.074 MHz, the other end of the CW and digital segment the owner uses ("alt")."""
ALT = {"10": 28.074}
import json
from concurrent.futures import ProcessPoolExecutor
import model2
from model2 import deck, JOBS, progress
from nol import deck_nol
from match import swr, GROUND_R
from pipeline import solve, combine
from provenance import stamp
NONE = {"ab_30", "ab_6", "st_6"}        # no element of their own, so no resonance to compare
AZ = (("EU", 40), ("JA", 325), ("SA", 150), ("VK", 250))
def one(a):
    k, f, el = a; V = []; fn = deck if k[:2] == "ab" else deck_nol; alt = {}
    if k[3:] in ALT:
        fa = ALT[k[3:]]; gn, gm, z = solve("onf_%s_alt" % k, fn(fa, el)); g = combine(gn, gm, fa)
        alt = dict(alt=dict(f=fa, swr=round(float(swr(z + GROUND_R)), 1), **{n: round(float(g[10, q]), 1) for n, q in AZ}))
    for r in (1.0, 0.5):            # second pass: half-length segments, to check convergence at resonance
        model2.REFINE = r; gn, gm, _ = solve("onf_%s_%g" % (k, r), fn(f, el)); g = combine(gn, gm, f); V.append([float(g[10, z]) for n, z in AZ])
    model2.REFINE = 1.0
    return dict(f=f, **{n: round(v, 1) for (n, z), v in zip(AZ, V[0])}, mesh={n: round(q - v, 1) for (n, z), v, q in zip(AZ, *V)}, **alt)
if __name__ == "__main__":
    M = json.load(open("match.json")); EL = {"ab": json.load(open("final_el.json")), "st": json.load(open("stock_el.json"))}
    J = [(k, M[k]["res"], EL[k[:2]]) for k in M if k not in NONE]
    miss = [k for k, f, _ in J if f is None]
    if miss: raise SystemExit("no match found near the band: %s" % miss)
    with ProcessPoolExecutor(JOBS) as px: R = dict(zip([j[0] for j in J], progress(px.map(one, J), len(J), 1)))
    for k, v in R.items(): print(k, v)
    json.dump(R, open("onfreq.json", "w"), indent=1); stamp("onfreq.json", inputs=["match.json", "final_el.json", "stock_el.json", "terrain_profiles.npz"])
