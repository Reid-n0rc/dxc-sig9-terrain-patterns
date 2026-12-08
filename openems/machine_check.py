"""Does another machine's openEMS give the Mac's answers? Two single elements on flat ground, about 3 to 4 minutes on the Mac's GPU.
Limits: 0.005 MHz, 0.2 ohm, 0.03 dB. A pass is recorded in check_passed, which openems_run.py requires.
Usage: machine_check.py [engine]   (gpu by default). Exit code 0 = match.   machine_check.py mac RUNDIR prints gains of a finished run."""
import paths, os, sys, numpy as np, openems_geo as g, model2 as m
from openems_model import build, load, gain
from pair2d import pair
from openems_run_cases import inputs
P = pair(m.G["a"], m.G["b"], 2 * m.G["b"], m.G["er"], 480); ANG = (10, 30, 60)
REF = {"10 m loop": (27.8662, 34.1, (-0.915, 2.372, -0.420)), "20 m fold": (14.4610, 33.8, (4.858, 3.459, -1.978))}          # Mac (Metal), two identical runs: resonance MHz, R ohm, gains dBi
def cross(f, z): return next((float(f[i] - z[i].imag * (f[i+1] - f[i]) / (z[i+1].imag - z[i].imag)) / 1e6, float(z[i].real)) for i in range(len(f) - 1) if z[i].imag < 0 <= z[i+1].imag)
def gains(run): D = load(run, 0); return [gain(D, e, 0) for e in ANG]
if __name__ == "__main__":
    if sys.argv[1:2] == ["mac"]: print(["%.3f" % v for v in gains(sys.argv[2])]); sys.exit()
    if os.path.exists("check_passed"): os.remove("check_passed")
    kw = dict(gap=g.GAP, rw=g.A, ae=g.AE, Rb=12.5, zbot=-8., ztop=12., dfar=.6, engine=(sys.argv[1:] or ["gpu"])[0]); bad = []
    x, y = g.xy("10"); T = g.r3(g.GAP + 2.44)
    for nm, w, f0, k in (("10 m loop", {"10": [(x, y, g.GAP), (x, y, g.r3(T - .06)), (x, y, T)]}, 28., dict(plate=g.r3(g.R), loops={"10": (.06, P)})),
                         ("20 m fold", {"b": [(0., 0., g.GAP), (0., 0., 4.74), (.006, 0., 4.74), (.006, 0., 3.70)]}, 14.6, dict(plate=.03, sig=1e6, pairs={"b": P}))):
        run = "runs/check_" + nm[:2]; M = build(run, w, [f0 * .85e6, f0 * 1.15e6], False, **k, **kw); f, r = cross(*M["sweep"]); G = gains(run); F, R, Q = REF[nm]
        print("CHECK %s: %.4f MHz (Mac %.4f), %.1f ohm (Mac %s), gain at %s deg %s (Mac %s), %.1f M cells, %.0f s" % (nm, f, F, r, R, ANG, np.round(G, 3), Q, M["cells"] / 1e6, M["seconds"]), flush=True)
        if abs(f - F) > .005 or (R and abs(r - R) > .2) or (Q and np.abs(np.subtract(G, Q)).max() > .03): bad.append(nm)
    if not bad: open("check_passed", "w").write(inputs())
    print("CHECK FAILED: " + ", ".join(bad) if bad else "CHECK PASSED"); sys.exit(bool(bad))
