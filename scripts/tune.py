"""Prune elements to series resonance, repeatedly, until the whole set settles.

Every element detunes its neighbours, so one pass is not enough. A resonance counts
only if reactance rises through zero with R < 120 ohm AND stays within 40 ohm when the
element is 1% longer or shorter. A sharper crossing is a coupling artefact nobody could
cut to. If an element has no such resonance, its cut-chart length is kept and reported."""
import json, numpy as np
from model2 import feed_z
CHART = {"10": 2.45, "12": 2.78, "17": 3.83, "20": 5.02, "30": 6.74, "40": 11.15, "80": 19.5}
SPAN = np.arange(0.84, 1.2501, 0.01)

def resonance(z_of, chart):
    Z = [z_of(chart * s) for s in SPAN]; found = []
    for i in range(1, len(SPAN) - 2):
        if not (Z[i].imag < 0 <= Z[i + 1].imag): continue
        lo, hi = chart * SPAN[i], chart * SPAN[i + 1]
        for _ in range(8):
            mid = (lo + hi) / 2
            if z_of(mid).imag < 0: lo = mid
            else: hi = mid
        L = (lo + hi) / 2; z = z_of(L)
        if z.real < 120 and max(abs(z_of(L * .99).imag), abs(z_of(L * 1.01).imag)) < 40: found.append((abs(L - chart), L))
    return min(found)[1] if found else None      # the one nearest the cut chart

def tune(deckfn, keys, freqs, passes=12):
    el = {k: CHART[k] for k in keys}; none = set()
    for n in range(passes):
        before = dict(el)
        for k in keys:
            L = resonance(lambda x: feed_z(deckfn(freqs[k], {**el, k: float(x)})), CHART[k])
            el[k] = round(float(L if L else CHART[k]), 4); (none.discard if L else none.add)(k)
        move = max(abs(el[k] / before[k] - 1) for k in keys)
        print("pass %d: %s  largest change %.2f%%" % (n + 1, el, 100 * move), flush=True)
        if move < 0.002: break
    else: raise SystemExit("tuning did not settle in %d passes" % passes)
    for k in keys:
        z = feed_z(deckfn(freqs[k], el))
        print("%3sm L=%.3f m (chart %.2f)  Z=%.1f%+.1fj%s" % (k, el[k], CHART[k], z.real, z.imag,
              "   NOTE: no stable resonance, chart length kept" if k in none else ""))
    return el, sorted(none)
