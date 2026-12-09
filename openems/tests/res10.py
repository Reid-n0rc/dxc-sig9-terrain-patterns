"""Where does NEC put the resonances near 10 m as its own segments are shortened, and with openEMS's stepped 40 m wire? Feed impedance only -> res10.json"""
import _paths; _paths.nec()
import json, sys, numpy as np, model2 as m, pynec_engine as pe
sys.path.insert(0, _paths.UP); import openems_geo, openems_nec as on; _paths.os.chdir(_paths.HERE)
from concurrent.futures import ProcessPoolExecutor
el = {k: v[0] for k, v in m.CHART.items()}; FS = [26.20, 26.26, 26.32, 26.38, 28.28, 28.34, 28.40, 28.46, 28.52, 28.025]
def job(a):
    name, ref, stepped, f = a; m.REFINE = ref; z = pe.feed_z(on.deck(f, "ab") if stepped else m.deck(f, el))
    if not np.isfinite(z): raise RuntimeError("non-finite impedance: %s %.3f" % (name, f))
    return name, f, z.real, z.imag
if __name__ == "__main__":
    V = [("segments x 1.0", 1., 0), ("segments x 0.7", .7, 0), ("segments x 0.5", .5, 0), ("stepped 40 m, segments x 0.7", .7, 1)]; out = {}
    with ProcessPoolExecutor(3) as p:
        for name, f, zr, zi in p.map(job, [(n, r, s, f) for n, r, s in V for f in FS]): out.setdefault(name, []).append((f, zr, zi)); print("%-30s %.3f MHz  Z %.1f%+.1fj" % (name, f, zr, zi), flush=True)
    json.dump(out, open("res10.json", "w"))
    for name, r in out.items():
        r = sorted(r); print("%-30s series resonances, MHz: %s" % (name, ["%.3f" % (f0 - a * (f1 - f0) / (b - a)) for (f0, _, a), (f1, _, b) in zip(r[:-1], r[1:]) if a < 0 <= b and f1 - f0 < .1]))
