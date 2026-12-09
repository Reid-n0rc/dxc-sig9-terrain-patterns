"""One antenna deck -> terrain-corrected pattern. Shared by every study that solves a deck itself."""
import re, numpy as np
from model2 import run
from mesa import parse_grid, bluff, feed
from terrain_w import w_mesa, kedge

_T = np.load("terrain_profiles.npz"); els = np.arange(90)
def _tilt():
    """downhill tilt credit per 1-deg azimuth (0-3 deg), smoothed"""
    R, prof, z0 = _T["r"], _T["prof"], float(_T["z0"]); m = R <= 500
    sh = np.clip(-np.degrees(np.arctan((prof[:, m] - z0) @ R[m] / (R[m] @ R[m]))), 0, 3.0)
    f = np.arange(360) / 5.0; i0 = np.floor(f).astype(int) % 72; w = f - np.floor(f)
    o = (1 - w) * sh[i0] + w * sh[(i0 + 1) % 72]
    k = np.exp(-0.5 * (np.arange(-10, 11) / 3.5) ** 2); k /= k.sum()
    return np.convolve(np.concatenate([o[-10:], o, o[:10]]), k, mode="valid")
shift = _tilt()

def tocomp(g):
    """raw [theta, phi] -> [elevation, compass azimuth]"""
    o = np.full((90, 360), -99.); ip = np.arange(360)
    for it in range(90): o[min(90 - it, 89), (90 - ip) % 360] = g[it]
    return o
def avg_gain(g, pec=False):
    """average over the sphere. Over perfect ground the pattern doesn't fall to zero at the horizon, so add its half step there"""
    th = np.radians(np.arange(90)); p = 10 ** (g / 10.0)
    return float(((p * np.sin(th)[:, None]).sum() + (0.5 * p[89].sum() if pec else 0)) * np.radians(1) ** 2 / (4 * np.pi))
def to_pec(t):
    """the same deck, radials included, over perfect ground. The answer agrees within 0.01 with free space."""
    return re.sub(r"^GN .*$", "GN 1", t, flags=re.M)
def agt(name, dk):
    a = avg_gain(parse_grid(run(name, to_pec(dk))), True)
    if not 0.9 <= a <= 1.1: raise RuntimeError("average gain %.3f out of range: %s" % (a, name))
    return a
def solve(name, dk, radials_too=False):
    """normalised compass grids (local ground, bluff ground) and feed impedance"""
    txt = run(name, dk); off = 10 * np.log10(agt(name + "_pec", dk))
    return tocomp(parse_grid(txt) - off), tocomp(bluff(dk, txt, radials_too) - off), feed(txt)[2]
def combine(gn, gm, f, h_eff=4.0):
    lam = 299.792458 / f; W = w_mesa(h_eff, lam)
    base = np.stack([np.interp(np.clip(els + shift[a], 0, 89), els, gn[:, a]) for a in range(360)], axis=1)
    return W * gm + (1 - W) * base - kedge(lam)
