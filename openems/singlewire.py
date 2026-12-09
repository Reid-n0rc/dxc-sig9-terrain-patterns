"""The insulated 10 m element alone on flat ground, without its end loop, in both engines. Usage: singlewire.py nec|openems"""
import paths, math, sys, numpy as np
if sys.argv[1] == "nec": paths.nec()
import openems_geo as g
x, y = g.xy("10"); T = g.r3(g.GAP + 2.44)
def cross(f, z): return [(round(float(f[i] - z[i].imag * (f[i+1] - f[i]) / (z[i+1].imag - z[i].imag)), 3), round(float(z[i].real), 1)) for i in range(len(f) - 1) if z[i].imag < 0 <= z[i+1].imag]
if sys.argv[1] == "nec":
    import model2 as m, pynec_engine as pe
    b = math.radians(m.B80); rot = lambda z: (x * math.cos(b) + y * math.sin(b), -x * math.sin(b) + y * math.cos(b), z); f = np.arange(26.8, 29.01, .2)
    h = [(g.GAP, 0), (g.GAP + .25, .05), (g.GAP + .85, .12), (T, .25)]
    ws = [(m.plate()[m.SLOT["10"] * m.NSPOKE // 360] if a == g.GAP else rot(a), rot(c), c - a, ms) for (a, _), (c, ms) in zip(h[:-1], h[1:])]
    for r in (1., .7, .5):
        m.REFINE = r; k = []
        for q in f:
            # write_deck expects a fold-back, so build this plain wire with the same plate and loads by hand
            t = m.write_deck("t", q, []).splitlines(); ae, li = m.insulation(); n = max(int(l.split()[1]) for l in t if l.startswith("GW")); i = next(i for i, l in enumerate(t) if l.startswith("GE")); W, L = [], []
            for p0, p1, d, ms in ws: n += 1; W.append("GW %d %d %s %.5f" % (n, math.ceil(d / (ms * r) - 1e-9), " ".join("%.5f" % v for v in (*p0[:2], p0[2] + m.G["hr"], *p1[:2], p1[2] + m.G["hr"])), ae)); L.append("LD 2 %d 0 0 0.0 %.5E 0.0" % (n, li))
            j = next(i for i, l in enumerate(t) if l.startswith("GN")); k.append(pe.feed_z("\n".join(t[:i] + W + t[i:j] + L + t[j:]) + "\n"))
        print("NEC segments x%.1f: resonance (MHz, ohm)" % r, cross(f, k), flush=True)
else:
    from openems_model import build
    for d in (.01, .006):
        M = build("runs/single", {"10": [(x, y, g.GAP), (x, y, T)]}, [24.2e6, 32.8e6], False, gap=g.GAP, plate=g.r3(g.R), rw=g.A, ae=g.AE, Rb=12.5, zbot=-8., ztop=12., dfar=.6, end=1e-4, dend=d); f, z = M["sweep"]
        print("openEMS tip mesh %.0f mm: resonance (MHz, ohm)" % (1e3 * d), cross(f / 1e6, z), flush=True)
