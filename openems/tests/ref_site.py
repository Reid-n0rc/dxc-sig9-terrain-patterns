"""The production case in small: the REAL terrain (../terr.npz), production box (60 m) and mesh, one bare vertical with 64 radials on the ground.
The mesh is turned relative to terrain and antenna: R25_s0, R25_s225, R25_s450. Gains are reported by direction on the ground, so all should agree.
Measures the orientation error of radial steps, soil staircase and box together. R3 = the 10.1 m vertical at 3.0, 3.5, 4.1 MHz; R18 = 3.9 m at 15.4, 18.1, 20.8; R50 = 1.42 m at 42.6, 50.1, 57.6 on the 6 m production mesh (40 m box). Names ending _b40 use a 40 m box, with the outside height taken 40 to 130 m out. Rerun-safe. SETUP=1 only builds."""
import _paths
import json, math, os, sys, numpy as np, openems_model as om
EL = (5, 10, 20, 30, 45, 60); F = {"R3": (10.1, 3.525), "R18": (3.9, 18.08), "R50": (1.42, 50.1), "R7": (10.1, 7.025), "R14": (5.05, 14.025), "R25": (2.83, 24.895)}; init0, call0 = om.Ground.__init__, om.Ground.__call__
om.Ground.__init__ = lambda self, terrain, file="../terr.npz": init0(self, terrain, file)
for c in sys.argv[1:]:
    if os.path.exists("site_%s.json" % c): print("DONE", c, "(already solved)"); continue
    b, t = c.split("_")[:2]; small = c.endswith("_b40"); H, f = F[b]; phi = float(t[1:]) / 10; s, co = math.sin(math.radians(phi)), math.cos(math.radians(phi))
    om.Ground.__call__ = lambda self, x, y, s=s, co=co: call0(self, np.asarray(x) * co + np.asarray(y) * s, -np.asarray(x) * s + np.asarray(y) * co)
    fr = np.array([.85, 1., 1.15]) * f * 1e6; p = "runs/site_" + c; su = bool(os.environ.get("SETUP"))
    M = om.build(p, {"v": [(0., 0., .05), (0., 0., H)]}, fr, True, gap=.05, plate=.03, rw=.0008, ae=.0008, setup_only=su, **(dict(Rb=40.) if small else {}), **(dict(dfar=.35, dsurf=.15, drad=.3, Rb=40.) if b == "R50" else {}))
    if su: continue
    om.settled(p)
    if not np.isfinite(np.concatenate([M["Z"].view(float), M["P"], M["tail"]])).all() or M["P"].min() <= 0 or np.abs(M["tail"]).max() > .3: raise RuntimeError("BAD RESULT %s" % c)
    G = om.Ground(True); g = [[[om.gain(om.load(p, i), e, a - phi, G.outside(a - phi + G.bearing, *((40, 130) if small or b == "R50" else ()))) for a in range(0, 360, 45)] for e in EL] for i in range(3)]
    if not np.isfinite(g).all(): raise RuntimeError("BAD GAIN %s" % c)
    json.dump(dict(f=list(fr), Z=[[z.real, z.imag] for z in M["Z"]], el=EL, ring=g, tail=list(map(float, M["tail"])), seconds=M["seconds"], cells=M["cells"]), open("site_%s.json" % c, "w"))
    print("DONE %s Z %s gain at 10 deg by direction from the leg %s (%.0f s)" % (c, np.round(M["Z"], 1), np.round(g[1][1], 2), M["seconds"]), flush=True)
