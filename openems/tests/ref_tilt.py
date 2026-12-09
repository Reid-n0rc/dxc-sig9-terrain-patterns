"""64 radials lying on a uniform tilted plane of soil (falls FALL m per 10 m). The fall line is turned on the mesh; the antenna stays fixed to the slope.
Names: R25_p0, R25_p225, R25_p450 = fall line 0, 22.5, 45 deg from +y. Gains are reported relative to the fall line, so all cases should agree.
Names ending _box use a 22 m box instead of 12.5 m. Limits: the far-field step assumes flat ground at z = 0 outside the box, and the square box cuts the plane differently at each angle. Rerun-safe."""
import _paths
import json, math, os, sys, numpy as np, openems_model as om
EL = (5, 10, 20, 30, 45, 60); F = {"R14": (5.05, 14.025), "R25": (2.83, 24.895)}; FALL = 2.; grid0 = om.grid
def grid(*a, **k): a = list(a); a[5] = True; return grid0(*a, **k)          # the slope cases' vertical mesh
om.grid = grid
for c in sys.argv[1:]:
    if os.path.exists("tilt_%s.json" % c): print("DONE", c, "(already solved)"); continue
    b, t = c.split("_")[:2]; big = c.endswith("_box"); huge = c.endswith("_box40"); H, f = F[b]; phi = float(t[1:]) / 10; s, co = math.sin(math.radians(phi)), math.cos(math.radians(phi))
    om.Ground.__call__ = lambda self, x, y, s=s, co=co: -FALL / 10 * (np.asarray(x) * s + np.asarray(y) * co) + 0 * (np.asarray(x) + np.asarray(y))
    fr = np.array([.85, 1., 1.15]) * f * 1e6; p = "runs/tilt_" + c
    M = om.build(p, {"v": [(0., 0., .05), (0., 0., H)]}, fr, False, gap=.05, plate=.03, rw=.0008, ae=.0008, Rb=40. if huge else 22. if big else 12.5, zbot=-13., ztop=16., dfar=.6); om.settled(p)
    if not np.isfinite(np.concatenate([M["Z"].view(float), M["P"], M["tail"]])).all() or M["P"].min() <= 0 or np.abs(M["tail"]).max() > .3: raise RuntimeError("BAD RESULT %s" % c)
    L = [math.dist(*e) for e in M["radials"]]; g = [[[om.gain(om.load(p, i), e, phi + a) for a in range(0, 360, 45)] for e in EL] for i in range(3)]
    if not np.isfinite(g).all(): raise RuntimeError("BAD GAIN %s" % c)
    json.dump(dict(f=list(fr), Z=[[z.real, z.imag] for z in M["Z"]], el=EL, ring=g, tail=list(map(float, M["tail"])), metal=sum(L)), open("tilt_%s.json" % c, "w"))
    print("DONE %s Z %s gain at 10 deg, downhill/across/uphill %s (%.0f m of radial metal, %.0f s)" % (c, np.round(M["Z"], 1), np.round([g[1][1][k] for k in (0, 2, 4)], 2), sum(L), M["seconds"]), flush=True)
