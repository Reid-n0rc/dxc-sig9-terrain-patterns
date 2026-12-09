"""Cell factors (fe, fm) that give a stepped wire the resonance and reactance slope of the STRAIGHT mesh wire with real 0.5 mm radius. The target is openEMS's own straight wire, never NEC.
Fitted at three path ratios, interpolated in k, then tested in directions that were not fitted."""
import _paths
import json, math, numpy as np, thinwire
from concurrent.futures import ThreadPoolExecutor
from dip import solve, h
m0 = 1.0   # target: the straight BARE mesh edge (thin-wire factors fail on cells this coarse, see straight.py)
val = lambda r: np.array([math.log(r["f"] * 2 * r["reach"]), math.log(r["slope"] / (2 * r["reach"]))]); S0 = solve(0, 0, m0, m0, "s0"); T = val(S0); print("straight: f x length %.2f, R %.1f, slope %.1f" % (S0["f"] * 2 * S0["reach"], S0["R"], S0["slope"]), flush=True); fit = {1.0: (math.log(m0), math.log(m0))}
for n, (az, t) in enumerate(((10, 0), (22.5, 0), (45, 0), (45, 22))):
    q = np.array([math.log(m0)] * 2)
    for it in range(6):
        r = solve(az, t, *np.exp(q), "f"); e = val(r) - T; print("  az %g tilt %g it %d fe %.4f fm %.4f: f x L %+.2f%% slope/L %+.2f%%" % (az, t, it, *np.exp(q), 100 * e[0], 100 * e[1]), flush=True)
        if abs(e).max() < .003: break
        if it == 0: J = np.stack([(val(solve(az, t, *np.exp(q + d), "f")) - val(r)) / .1 for d in (np.array([.1, 0]), np.array([0, .1]))], 1)
        q = q - np.linalg.solve(J, e)
    fit[r["k"]] = tuple(q)
ks = sorted(fit); json.dump(dict(h=h, m0=m0, k=ks, ln_fe=[fit[k][0] for k in ks], ln_fm=[fit[k][1] for k in ks]), open("fit.json", "w"))
for az, t in ((5, 0), (16, 0), (35, 0), (0, 10), (0, 22), (20, 15), (30, 22)):
    k = float(abs(np.array([math.cos(math.radians(t)) * math.cos(math.radians(az)), math.cos(math.radians(t)) * math.sin(math.radians(az)), math.sin(math.radians(t))])).sum()); f = [math.exp(np.interp(k, ks, [fit[q][i] for q in ks])) for i in (0, 1)]
    r, u = solve(az, t, *f, "t"), solve(az, t, m0, m0, "u"); print("TEST az %g tilt %g k %.2f fe %.3f fm %.3f: f x L %+.2f%% slope/L %+.2f%% (no step correction: %+.2f%% %+.2f%%)" % (az, t, k, *f, *(100 * (val(r) - T)), *(100 * (val(u) - T))), flush=True)
