"""Solve a NEC-2 deck with PyNEC and write the parts of a NEC .out file that the
pipeline parses. Used by model2.run() wherever 4nec2's Windows engine is absent."""
import math, numpy as np

def load(lines, pattern=True):
    import PyNEC
    c = PyNEC.nec_context(); g = c.get_geometry(); shape = None
    for ln in lines:
        p = ln.split()
        if not p: continue
        k, a = p[0], [float(v) for v in p[1:]] if p[0] not in ("CM", "CE") else []
        a += [0.0] * (10 - len(a))
        if k in ("CM", "CE", "EN"): pass
        elif k == "GW": g.wire(int(a[0]), int(a[1]), *a[2:8], a[8], 1.0, 1.0)
        elif k == "GE": c.geometry_complete(int(a[0]))
        elif k == "EK": c.set_extended_thin_wire_kernel(True)
        elif k == "LD": c.ld_card(*[int(v) for v in a[:4]], *a[4:7])
        elif k == "GN":
            if int(a[0]) == 0: raise ValueError("GN 0 is not used: it has no near-field ground loss. Use GN 2 and explicit radials")
            c.gn_card(int(a[0]), int(a[1]), a[4], a[5], a[6], a[7], a[8], a[9])
        elif k == "EX": c.ex_card(int(a[0]), int(a[1]), int(a[2]), 0, a[4], a[5], 0, 0, 0, 0)
        elif k == "FR": c.fr_card(0, 1, a[4], 0)
        elif k == "RP":
            shape = (int(a[1]), int(a[2]))
            if pattern: c.rp_card(int(a[0]), *shape, 1, 0, 0, 0, a[4], a[5], a[6], a[7], 0, 0)
        else: raise ValueError("card %s not supported by pynec_engine" % k)
    return c, shape

def feed_z(text):
    c, _ = load(text.splitlines(), pattern=False); c.xq_card(0)
    return complex(np.ravel(c.get_input_parameters(0).get_impedance())[0])

def solve(inp, out):
    with open(inp) as fh: c, shape = load(fh)
    ip, cu, rp = c.get_input_parameters(0), c.get_structure_currents(0), c.get_radiation_pattern(0)
    z = complex(np.ravel(ip.get_impedance())[0]); v = complex(np.ravel(ip.get_voltage())[0])
    i = complex(np.ravel(ip.get_current())[0])
    e = lambda *xs: " ".join("%.5E" % x for x in xs)
    L = ["ENGINE: PyNEC", "", "- - - CURRENTS AND LOCATION - - -", "SEG TAG X Y Z LENGTH REAL IMAG MAG PHASE"]
    cols = [np.ravel(f()) for f in (cu.get_current_segment_number, cu.get_current_segment_tag,
            cu.get_current_segment_center_x, cu.get_current_segment_center_y,
            cu.get_current_segment_center_z, cu.get_current_segment_length, cu.get_current)]
    for s, t, x, y, zc, sl, I in zip(*cols):
        I = complex(I)
        L.append("%d %d %s" % (s, t, e(x, y, zc, sl, I.real, I.imag, abs(I), math.degrees(math.atan2(I.imag, I.real)))))
    L += ["", "- - - ANTENNA INPUT PARAMETERS - - -", "", "TAG SEG VOLTAGE CURRENT IMPEDANCE", "",
          "1 %d %s" % (int(np.ravel(ip.get_segment())[0]), e(v.real, v.imag, i.real, i.imag, z.real, z.imag)),
          "", "- - - RADIATION PATTERNS - - -", ""]
    # flat arrays run theta-fastest
    V, H, T = [np.array(f()).reshape(shape, order="F") for f in (rp.get_gain_vert, rp.get_gain_horiz, rp.get_gain_tot)]
    if not np.isfinite(T).all(): raise RuntimeError("%s: non-finite gain from PyNEC" % inp)
    if np.abs(10 * np.log10(10 ** (V / 10) + 10 ** (H / 10)) - T)[T > -40].max() > 0.01:
        raise RuntimeError("%s: V + H power does not equal total" % inp)
    G = [np.maximum(q, -999.99) for q in (V, H, T)]
    for it in range(shape[0]):
        for ip_ in range(shape[1]):
            L.append("  %.2f  %.2f  %.2f  %.2f  %.2f  -" % (it, ip_, G[0][it, ip_], G[1][it, ip_], G[2][it, ip_]))
    with open(out, "w") as fh: fh.write("\n".join(L) + "\n")
