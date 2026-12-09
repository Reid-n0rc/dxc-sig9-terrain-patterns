"""As-built NEC on flat ground (explicit radials, GN 2) swept in frequency: feed impedance and the 10 degree ring at each step -> sweep_<name>.json.
Only the solve frequency changes; nothing is tuned.   python sweep_band.py 26.0 29.6 0.05 10"""
import _paths; _paths.nec()
import json, sys, numpy as np, model2 as m, pynec_engine as pe
from concurrent.futures import ProcessPoolExecutor
AZ = json.load(open("../openems_results.json"))["azs"]; el = {k: v[0] for k, v in m.CHART.items()}
def job(f):
    c, shape = pe.load(m.deck(f, el).splitlines()); g = np.array(c.get_radiation_pattern(0).get_gain_tot()).reshape(shape, order="F"); z = complex(np.ravel(c.get_input_parameters(0).get_impedance())[0])
    if not (np.isfinite(g).all() and np.isfinite(z)): raise RuntimeError("non-finite result at %.3f MHz" % f)
    return [f, z.real, z.imag, [round(float(g[80, int(round((90 - a) % 360))]), 3) for a in AZ]]
if __name__ == "__main__":
    lo, hi, st, name = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; res = []
    with ProcessPoolExecutor(int(sys.argv[5]) if len(sys.argv) > 5 else 3) as p:
        for r in p.map(job, [round(x, 4) for x in np.arange(lo, hi + 1e-9, st)]): res.append(r); print("%.3f MHz  Z %.1f%+.1fj" % tuple(r[:3]), flush=True)
    json.dump(res, open("sweep_%s.json" % name, "w")); print("wrote sweep_%s.json, %d frequencies" % (name, len(res)))
