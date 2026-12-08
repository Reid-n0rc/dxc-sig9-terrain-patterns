"""Leg-south variant: the whole antenna turned so the L runs 180 deg. Full terrain and bluff correction."""
import numpy as np, json
from model2 import deck, BANDS
from pipeline import solve, combine
from provenance import stamp
el = json.load(open("final_el.json")); R = np.load("refined.npz"); G, D, res = {}, {}, {}
for b, f in BANDS:
    if b in ("80", "40", "6"): continue
    D[b] = deck(f, el, b80=180.0); gn, gm, _ = solve("jas" + b, D[b]); G[b] = combine(gn, gm, f)
    res[b] = {t: {"%s%d" % (n, e): round(float(q[e, az]), 1) for n, az in (("ja", 325), ("eu", 40)) for e in (5, 10)}
              for t, q in (("asbuilt", R["ab_" + b]), ("noL", R["st_" + b]), ("legS", G[b]))}
    print(b, res[b], flush=True)
np.savez("legsouth.npz", **G); stamp("legsouth.npz", decks=D, inputs=["terrain_profiles.npz"])
json.dump(res, open("ja_variants.json", "w"), indent=1)
