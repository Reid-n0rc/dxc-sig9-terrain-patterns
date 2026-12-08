"""Antenna geometry for openEMS, taken from the NEC model (model2.py) so both engines solve the same antenna.
Frame: +y = bearing of the 80 m leg, z = 0 at the radial plate. openEMS wires follow the mesh axes, so positions are rounded
to 1 mm and the 40 m wire steps in to the pole at 7.6 m and 8.4 m instead of slanting between spreaders.

Fold-backs. All except 40 m lie against their own wire, jackets touching (owner): 2.44 mm between centres, too close to mesh.
pair2d.py solves the real cross-section, and the mesh is matched to it:
  20, 30 m          two wires drawn DRAWN apart, with the real pair's capacitance and inductance in both modes
  10, 12, 17, 80 m  the 6 cm end loop is one wire with the pair's equivalent radii
  40 m              two wires at their real spacing, on opposite sides of the pole tip
foldcheck2.py tests this against an independent wire solver."""
import math
import model2 as m
from pair2d import pair
F = dict(m.BANDS); G = m.G; A, AE = G["a"], m.insulation()[0]; GAP = round(G["gap"], 3); R = m.plate_r(); r3 = lambda v: round(v, 3) + 0.0; DRAWN = 0.006
def xy(k): a = math.radians(m.SLOT[k]); return r3(R * math.sin(a)), r3(R * math.cos(a))
def wires(cfg):
    W = {}
    for k in (["80"] if cfg == "ab" else ["30"]) + ["40", "20", "17", "12", "10"]:
        x, y = xy(k); L, fb = m.CHART[k]
        if k == "80": zl = G["zl"]; e = r3(y + L - fb - (zl - GAP)); W[k] = [(x, y, GAP), (x, y, zl), (x, r3(e - fb), zl), (x, e, zl)]
        elif k == "40":
            s, T = r3(G["s40"]), G["top"]; ys = r3(-(m.SPREADERS["mk2"][-1][1])); up = [(x, y, GAP), (x, y, 7.6), (x, ys, 7.6), (x, ys, 8.4), (x, -s, 8.4), (x, -s, T), (x, 0.0, T)]
            W[k] = up + [(x, 0.0, r3(T - (L - sum(math.dist(a, b) for a, b in zip(up[:-1], up[1:])))))]
        else:
            zt = r3(GAP + L - fb); W[k] = [(x, y, GAP), (x, y, zt)]; u = (x, r3(y - DRAWN)) if k == "30" else (r3(x + math.copysign(DRAWN, -x)), y)
            if fb > 0.1: W[k] += [(*u, zt), (*u, r3(zt - fb))]
            else: W[k].insert(1, (x, y, r3(zt - fb)))                     # the looped end is a separate piece
    return W
def folds(cfg):
    """pairs= and loops= for openems_model.build()"""
    q = lambda D: pair(G["a"], G["b"], D, G["er"], 480); t = q(2 * G["b"]); K = wires(cfg)
    return dict(pairs={k: q(G["s40"]) if k == "40" else t for k in K if k == "40" or m.CHART[k][1] > 0.1}, loops={k: (m.CHART[k][1], t) for k in K if k != "40" and m.CHART[k][1] < 0.1})
