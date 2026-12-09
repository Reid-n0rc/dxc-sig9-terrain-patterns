"""Where does the model match best, and how does that compare with the real antenna?

The wires are cut to the manufacturer's chart and nothing is tuned, so this is an independent test
of the geometry. It says nothing about the pattern: see sensitivity.py for that. Ground loss near the
antenna is in the model (Sommerfeld ground, explicit radials), so nothing is added to the resistance."""
import json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from model2 import deck, feed_z, BANDS, JOBS
from nol import deck_nol
from provenance import stamp
LIMIT = 1.5; SPAN = np.arange(0.94, 1.1301, 0.004)
def swr(z):
    g = abs((z - 50) / (z + 50)); return (1 + g) / (1 - g)
if __name__ == "__main__":
    M = {}
    with ProcessPoolExecutor(JOBS) as px:
        for cfg, fn, f_ in (("ab", deck, "final_el.json"), ("st", deck_nol, "stock_el.json")):
            el = json.load(open(f_))
            for b, f in BANDS:
                if cfg == "st" and b == "80": continue
                z = feed_z(fn(f, el)); s = swr(z); Z = list(px.map(feed_z, [fn(f * k, el) for k in SPAN]))
                S = [swr(q) for q in Z]
                # best match nearest the band: a dip in SWR. Zero reactance is not a safe test, because a neighbouring
                # wire can give a good match without a clean zero crossing (stock 10 m, beside the 30 m element's overtone).
                low = [i for i in range(1, len(S) - 1) if S[i] < S[i - 1] and S[i] <= S[i + 1]]; dip = [i for i in low if S[i] < 3]
                # A wire with low resistance never gets below 3 (80 m as built, about 15 ohm). Without a better dip, accept one within
                # 3 steps of a series resonance, where the reactance rises through zero. With low R the lowest SWR lies a step or two above
                # the crossing. Its SWR is reported with it.
                dip = dip or [i for i in low if any(Z[j].imag < 0 <= Z[j + 1].imag for j in range(max(0, i - 3), min(len(Z) - 1, i + 3)))]
                i = min(dip, key=lambda q: abs(SPAN[q] - 1)) if dip else None
                M[cfg + "_" + b] = dict(r=round(z.real, 1), x=round(z.imag, 1), swr=round(s, 1), ok=bool(s < LIMIT),
                                        res=None if i is None else round(float(f * SPAN[i]), 2), off=None if i is None else round(float(100 * (SPAN[i] - 1)), 1),
                                        best=None if i is None else round(float(S[i]), 1))
                print(cfg, b, M[cfg + "_" + b], flush=True)
    json.dump(M, open("match.json", "w"), indent=1); stamp("match.json", inputs=["final_el.json", "stock_el.json"])
