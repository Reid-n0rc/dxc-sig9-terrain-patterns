"""Leg-south variant: the whole antenna turned so the L runs 180 deg, as-built lengths.
Terrain-corrected WITHOUT the bluff splice, so compare only within ja_variants.json."""
import numpy as np, json
from model2 import deck, run, BANDS
from mesa import parse_grid
from agt import avg_gain, to_pec
from doublet import tocomp, shift, els
from terrain_w import kedge
from provenance import stamp
el = json.load(open("final_el.json")); C = np.load("corrected.npz"); S = np.load("stock_corrected.npz")
G, D, res = {}, {}, {}
for b, f in BANDS:
    if b in ("80", "40", "6"): continue
    D[b] = deck(f, el, b80=180.0)
    g = parse_grid(run("jas" + b, D[b])); a = avg_gain(parse_grid(run("jasp" + b, to_pec(D[b]))))
    if not 0.9 <= a <= 1.1: raise SystemExit("average gain %.3f out of range: %s m" % (a, b))
    G[b] = g - 10 * np.log10(a); c = tocomp(G[b])
    legs = np.stack([np.interp(np.clip(els + shift[i], 0, 89), els, c[:, i]) for i in range(360)], axis=1) - kedge(299.792458 / f)
    res[b] = {t: {"%s%d" % (n, e): round(float(q[e, az]), 1) for n, az in (("ja", 325), ("eu", 40)) for e in (5, 10)}
              for t, q in (("asbuilt", C[b + "_corr"]), ("noL", S[b + "_corr"]), ("legS", legs))}
    print(b, res[b])
np.savez("legsouth.npz", **G); stamp("legsouth.npz", decks=D)
json.dump(res, open("ja_variants.json", "w"), indent=1)
