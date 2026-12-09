"""Far fields from the finished runs -> openems_results.json. Azimuths are compass degrees, true.
Usage: openems_results.py [RUNS_FOLDER]   (default: runs). Every run must have been solved with the model files in this folder.
Each result carries LIMITS, the measured limits of the method: quote them with any number.
Local terrain is in the model. Loss over the distant horizon is NOT included; slope_compare.py adds the knife-edge loss back to
the NEC terrain result so that both are on the same footing."""
import paths, json, os, re, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from openems_model import load, gain, Ground
from openems_run_cases import inputs
from model2 import B80 as B
DX = {"EU": 40, "JA": 325, "SA": 150, "VK": 250}; ELS = list(range(2, 31)) + list(range(33, 91, 3)); AZS = list(range(0, 360, 5))
LIMITS = [  # measured 2026-12-08 on the real terrain with one vertical and 64 radials, mesh turned 0, 22.5 and 45 deg (tests/ref_site.py). Carried with every result.
    "Mesh-orientation error at 10 deg elevation (largest change over eight directions): 0.38, 0.51, 0.54 dB at 6.0, 7.0, 8.1 MHz; 0.35, 0.20, 0.30 dB at 11.9, 14.0, 16.1 MHz; 0.23, 0.20, 0.18 dB at 15.4, 18.1, 20.8 MHz; 0.17, 0.18, 0.18 dB at 21.2, 24.9, 28.6 MHz. The limit set beforehand was 0.3 dB.",
    "Within that limit at 10 deg: 20, 17, 15, 12 and 10 m. Not within it: 40 m (0.66 dB in a 40 m box, 0.51 in the 60 m box), and 30 m by its nearest tests. 80 m fails it (0.67 dB at 3.5 MHz). 6 m fails it (0.83 dB at 50.1 MHz) and has no case.",
    "Above 30 deg elevation the gains are NOT reliable: they change by 1 to 4 dB with mesh orientation, mostly toward the downhill side. Cause: the far-field step assumes flat ground outside the box.",
    "The ground height assumed outside the box (mean terrain 60 to 150 m out) is a model assumption. A reflection-zone rule changes gain at 10 deg by up to 0.9 dB at 12 MHz, 0.6 dB at 16 MHz and 0.25 dB or less from 21 MHz up.",
    "Radials are bare mesh edges and act about 70 mm thick. NEC puts thick against 0.5 mm wire at +0.2 to +0.4 dB at 10 deg (rough).",
    "Radials follow mesh edges in steps (1.4 times the true length on the slope). No test measures an error common to all 64 stepped radials on soil.",
    "Open error: four sloping radials in air differ from straight-wire NEC by 0.4 to 1.3 dB at 21 MHz, unexplained.",
    "The 40 m wire is stepped in at 7.6 and 8.4 m, which puts its 15 m resonance about 1.5% higher than NEC's slanted wire. 15 m patterns change by several dB over 2% in frequency, so compare 15 m only at matched resonance.",
    "Loss over the distant horizon is not included. Trees, houses, feedline current and tuner loss are not modelled. Soil is uniform (13, 0.008 S/m, assumed).",
    "On flat ground openEMS and NEC differ by several dB on 15 m and 10 m (resonance offset; deep nulls off resonance). Compare slope with flat inside openEMS, not openEMS with NEC, on those bands."]
def one(a):
    runs, run, i, b = a; D = load(os.path.join(runs, run), i); G = Ground("slope" in run); z = lambda az: G.outside(az) if G.on else 0.0
    cuts = {n: [gain(D, e, az - B, z(az)) for e in ELS] for n, az in DX.items()}; ring = [gain(D, 10, az - B, z(az)) for az in AZS]
    sens = {n: [gain(D, 10, az - B, z(az) + d) for d in (-2, 2)] for n, az in DX.items()} if G.on else {}
    return run, b, dict(cuts=cuts, ring=ring, outside=sens)
if __name__ == "__main__":
    runs = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath("runs"); J = []; R = {}; tag = inputs()
    t = float(np.load("terr.npz")["b"])
    if abs(B - t) > 1e-6: raise SystemExit("model2.py has the leg at %g deg but terr.npz is turned to %g" % (B, t))
    for r in sorted(os.listdir(runs)):
        if not re.fullmatch(r"(ab|st)_(slope|flat)_(hf|6m)", r): continue
        if not os.path.exists("%s/%s/done" % (runs, r)): print("NOT FINISHED: %s" % r); continue
        d = json.load(open("%s/%s/done" % (runs, r)))
        if d["inputs"] != tag: raise SystemExit("%s was solved with a different model (%s, this folder is %s)" % (r, d["inputs"], tag))
        J += [(runs, r, i, b) for i, b in enumerate(d["bands"])]; c, g, _ = r.split("_")
        for b in d["bands"]: R["%s_%s_%s" % (c, g, b)] = dict(Z=d["Z"][b], tail_db=d["tail_db"][b], cells=d["cells"], seconds=d["seconds"])
    if not J: raise SystemExit("no finished runs in " + runs)
    with ProcessPoolExecutor(4) as p:
        for run, b, o in p.map(one, J): c, g, _ = run.split("_"); R["%s_%s_%s" % (c, g, b)].update(o)
    bad = [k for k, v in R.items() if not np.isfinite(v["ring"] + sum(v["cuts"].values(), [])).all()]
    if bad: raise SystemExit("gains that are not numbers: %s" % bad)
    json.dump(dict(els=ELS, azs=AZS, dx=DX, bearing=B, inputs=tag, limits=LIMITS, r=R), open("openems_results.json", "w")); print("%d band results, 80 m leg at %g deg, model %s" % (len(R), B, tag))
