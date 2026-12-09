"""Staircase test. The same antenna (2.83 m bare vertical, 4 radials of 10 m) with radials along the mesh axes or turned 45 deg.
  Names: S4c_... = with the step correction (step_fit.json). S4_a0, S4_a225, S4_a450 = turned 0, 22.5, 45 deg. S4f_... = 0.2 m cells over the radials and 0.3 m beyond
  S4  radials on flat soil: at 0 deg there are no steps at all, so any change with angle is staircase error
  D4  base 5 m above soil, radials sloping down 3.7 m over their length, as on the bluff: vertical steps only / both.
                    Nothing touches the soil, so NEC can solve it with straight wires
Production mesh. Rerun-safe. Usage: ref_turn.py CASE ... (SETUP=1 only builds)"""
import _paths
import json, math, os, sys, numpy as np, openems_model as om
EL = (5, 10, 20, 30, 45, 60, 75); grid0 = om.grid; pick = lambda L, v: float(L[np.abs(L - v).argmin()])
for c in sys.argv[1:]:
    if os.path.exists("ref_%s.json" % c): print("DONE", c, "(already solved)"); continue
    b, t = c.split("_"); fine = b.endswith("f"); fixed = b.endswith("c"); b = b[:2]; rot = float(t[1:]) / 10; zg = -5. if b == "D4" else 0.; drop = 3.7 if b == "D4" else 0.; hor = math.sqrt(100 - drop ** 2)
    RAD = []
    def paths(x, y, z, g, n):
        E = set(); RAD.clear()
        for i in range(4):
            a = math.radians(rot + 90 * i); P = [(0., 0., 0.)]
            for r in np.arange(0, hor + .01, .05):
                p = pick(x, r * math.sin(a)), pick(y, r * math.cos(a)), pick(z, -drop * r / hor); q = P[-1]
                for s in ((p[0], q[1], q[2]), (p[0], p[1], q[2]), p):
                    if s != P[-1]: P.append(s)
            e = {tuple(sorted(e)) for e in zip(P[:-1], P[1:])}; E |= e; RAD.append((sum(math.dist(*q) for q in e) / 10., e))
        print("PATH %s: %.2f m per radial, true length 10 m" % (c, sum(math.dist(*e) for e in E) / 4), flush=True); return E
    def grid(*a, **k):
        a = list(a)
        if zg: a[5] = True                      # the slope cases' vertical mesh: 0.2 m cells down to -5.6 m
        L = grid0(*a, **k); L[2] = np.unique(np.round(np.append(L[2][np.abs(L[2] - zg) > .06], zg), 5)) if zg else L[2]; return L
    def fix(CS, x, y, z, zg=zg):
        """scale eps (and soil conductivity) by fe and mu by 1/fm in the four cells round every stepped edge; factors from the radial's path ratio (step_fit.json)"""
        T = json.load(open("step_fit.json")); L = (x, y, z); C = {}
        for k, edges in RAD:
            lf = [float(np.interp(k, T["k"], T[n])) for n in ("ln_fe", "ln_fm")]
            for a, b in edges:
                q = [i for i in range(3) if a[i] != b[i]][0]; o = [i for i in range(3) if i != q]; i0, i1 = sorted(int(np.abs(L[q] - v[q]).argmin()) for v in (a, b)); j = [int(np.abs(L[i] - a[i]).argmin()) for i in o]
                for m in range(i0, i1):
                    for u in (-1, 0):
                        for v in (-1, 0): c = [0, 0, 0]; c[q] = m; c[o[0]] = j[0] + u; c[o[1]] = j[1] + v; C.setdefault(tuple(c), []).append(lf)
        G = {}
        for c, v in C.items():
            m = np.mean(v, 0); soil = (z[c[2]] + z[c[2] + 1]) / 2 < zg; G.setdefault((round(m[0] / .02), round(m[1] / .01), soil), []).append(c)
        for n, ((a, b, soil), cells) in enumerate(sorted(G.items())):
            if a == 0 and b == 0: continue
            fe, fm = math.exp(a * .02), math.exp(b * .01); mat = CS.AddMaterial("step%d" % n, epsilon=(13. if soil else 1.) * fe, mue=1 / fm, **(dict(kappa=.008 * fe) if soil else {}))
            for c in cells: mat.AddBox([L[i][c[i]] for i in range(3)], [L[i][c[i] + 1] for i in range(3)], priority=5)
        print("STEP FIX %s: %d cells in %d groups, path ratios %s" % (c_name, len(C), len(G), sorted({round(k, 2) for k, _ in RAD})), flush=True)
    c_name = c
    if fixed and not hasattr(om, "STEP_FIX"): raise SystemExit("%s needs the step-correction hook, which the production openems_model.py does not have (adding it would change the fingerprint of every run). In a COPY of openems_model.py add 'STEP_FIX = None' at module level and, in build() after the radial lines, 'if STEP_FIX: STEP_FIX(CS, x, y, z)'." % c)
    if fixed: om.STEP_FIX = fix
    om.radial_paths, om.grid = paths, grid; om.Ground.__call__ = lambda s, x, y, zg=zg: np.full(np.broadcast(np.asarray(x), np.asarray(y)).shape, zg)
    fr = np.array([14.025, 21.025, 24.895, 28.025]) * 1e6; su = bool(os.environ.get("SETUP"))
    M = om.build("runs/ref_" + c, {"v": [(0., 0., .05), (0., 0., 2.83)]}, fr, False, gap=.05, plate=.03, rw=.0008, ae=.0008, Rb=12.5, zbot=-13. if zg else -8., ztop=10., dfar=.3 if fine else .6, drad=.2 if fine else .35, setup_only=su)
    if su: continue
    om.settled("runs/ref_" + c)
    if not np.isfinite(np.concatenate([M["Z"].view(float), M["P"], M["tail"]])).all() or M["P"].min() <= 0 or np.abs(M["tail"]).max() > .3: raise RuntimeError("BAD RESULT %s: Z %s tail %s" % (c, M["Z"], M["tail"]))
    g = [[[om.gain(om.load("runs/ref_" + c, i), e, rot + q, zg) for e in EL] for q in (0., 45.)] for i in range(len(fr))]
    json.dump(dict(f=list(fr), Z=[[z.real, z.imag] for z in M["Z"]], el=EL, gain_along_between=g, tail=list(map(float, M["tail"])), seconds=M["seconds"]), open("ref_%s.tmp" % c, "w")); os.replace("ref_%s.tmp" % c, "ref_%s.json" % c)
    print("DONE %s %s (%.1f M cells, %.0f s)" % (c, np.round(M["Z"], 1), M["cells"] / 1e6, M["seconds"]), flush=True)
