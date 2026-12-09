"""15 m (and 12, 17 m) on flat ground: the new NEC model (explicit radials, GN 2, leg 324) at shifted frequencies against openEMS's finished flat run.
Does a small frequency offset between the engines explain the pattern difference?"""
import _paths; _paths.nec()
import json, sys, numpy as np, model2 as m, pynec_engine as pe
from concurrent.futures import ProcessPoolExecutor
O = json.load(open("../openems_results.json")); el = json.load(open("../../data/final_el.json")); AZ = np.array(O["azs"])
def job(a):
    b, s = a; f = dict(m.BANDS)[b] * s; c, shape = pe.load(m.deck(f, el).splitlines()); g = np.array(c.get_radiation_pattern(0).get_gain_tot()).reshape(shape, order="F"); z = complex(np.ravel(c.get_input_parameters(0).get_impedance())[0])
    th = 80; ring = np.array([g[th, int(round((90 - a) % 360))] for a in AZ]); return b, s, z, ring.tolist(), shape
if __name__ == "__main__":
    J = [(b, s) for b in sys.argv[1:] for s in (.97, .98, .99, 1., 1.01, 1.02, 1.03)]
    with ProcessPoolExecutor(3) as p:
        for b, s, z, ring, shape in p.map(job, J):
            o = np.array(O["r"]["ab_flat_" + b]["ring"]); d = o - np.array(ring); print("%s m NEC at x%.2f: Z %.0f%+.0fj (openEMS %.0f%+.0fj) | openEMS - NEC at 10 deg: mean %+.2f, RMS about the mean %.2f, largest %.2f" % (b, s, z.real, z.imag, *O["r"]["ab_flat_" + b]["Z"], d.mean(), d.std(), np.abs(d).max()), flush=True)
