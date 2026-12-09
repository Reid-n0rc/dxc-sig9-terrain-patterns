"""Guards and sanity values for one finished case: slope_checks.py RUNS_FOLDER RUN (for example: runs ab_slope_hf). Raises on any
failure; changes nothing. Keep the printed output beside the results (checks_<case>.log).
Checks: port records finite, non-zero, died away, not growing (settled); tail within 0.1 dB; fields finite; resistance positive;
power leaving the box no more than the input; far-field power (hemisphere integral of gain) no more than the power leaving the box above ground."""
import paths, sys, os, json, pickle, numpy as np
from concurrent.futures import ProcessPoolExecutor
from openems_model import load, gain, settled, Ground

d, run = sys.argv[1], sys.argv[2]; path = os.path.join(d, run)
def one(i):
    D = load(path, i); G = Ground("slope" in run); fin = all(np.isfinite(E).all() and np.isfinite(H).all() for _, E, H, _ in D["S"].values()); o = [0, 0]
    for n, (P, E, H, dS) in D["S"].items():
        k = "xyz".index(n[0]); u, v = (k + 1) % 3, (k + 2) % 3; s = .5 * np.real(E[u] * np.conj(H[v]) - E[v] * np.conj(H[u])) * dS
        if n == "zp": o[0] += s.sum()
        elif n == "zm": o[1] += s.sum()
        else: o[0] += s.sum()                       # side faces: air and soil together (the ground line is not flat on a slope)
    e = np.arange(2.5, 90, 5); A = np.arange(0, 360, 15); far = sum(np.mean([10**(gain(D, x, a, G.outside(a) if G.on else 0.0) / 10) for a in A]) * np.cos(np.radians(x)) for x in e) * np.radians(5) / 2
    return i, fin, o[0] / D["P"], o[1] / D["P"], far, D["P"]
if __name__ == "__main__":
    q = json.load(open(path + "/done")); assert q["inputs"] == __import__("openems_run_cases").inputs(), "solved with a different model"; M = pickle.load(open(path + "/model.pkl", "rb")); settled(path); bad = []
    with ProcessPoolExecutor(4) as p: R = list(p.map(one, range(len(q["bands"]))))
    print("%s: settled() passed; %d cells; %.0f min" % (run, q["cells"], q["seconds"] / 60))
    for (i, fin, top, bot, far, P), b in zip(R, q["bands"]):
        z = q["Z"][b]; t = q["tail_db"][b]; out = top + bot
        print("%3s m %7.3f MHz  Z %6.1f%+7.1fj  tail %+.3f dB  input %.3e W  leaves box: sides+top %.3f, bottom %.3f, total %.3f  far field %.3f (%.1f dB)" % (b, M["freqs"][i] / 1e6, z[0], z[1], t, P, top, bot, out, far, 10 * np.log10(far)))
        if not fin: bad.append(b + ": fields not finite")
        if not (z[0] > 0 and P > 0): bad.append(b + ": resistance or input power not positive")
        if abs(t) > 0.1: bad.append(b + ": tail %.3f dB" % t)
        if out > 1.0: bad.append(b + ": more power leaves the box than was put in (%.3f)" % out)
        if far > top: bad.append(b + ": far field (%.3f) exceeds power through the sides and top (%.3f)" % (far, top))
        if not np.isfinite([top, bot, far]).all(): bad.append(b + ": non-finite sanity value")
    if bad: raise SystemExit("FAILED: " + "; ".join(bad))
    print("ALL CHECKS PASSED")
