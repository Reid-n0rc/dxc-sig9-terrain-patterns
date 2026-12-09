"""Run this first at any new site: how much does NEC-2's ground model change a plain vertical's gain?

A quarter-wave vertical, fed against N ground radials, is solved at each frequency three ways:
  screen   NEC-2's radial-screen card (GN 0 N). Here only as a comparison: it gives the perfect-ground feed impedance, so the
           near-field ground loss is missing, and in the far field (RP 0) the radials do not count. The site's own decks must not use it.
  wires    every radial a wire over Sommerfeld ground (GN 2), at each of several heights, because NEC-2 cannot put wire on or in soil.
  agt      the same wires over perfect ground (GN 1): the average gain test. It must be 0.9 to 1.1, or the model is wrong.
It prints gain toward the horizon at 5, 10, 30 and 60 degrees elevation and the feed impedance.

How to read it: compare screen against wires band by band, not at one frequency. At the site this repo models the two agreed at 7 MHz
and differed by up to 2 dB at 10 degrees from 14 to 28 MHz. Where the heights disagree, report the spread as a limit of the model.
They can disagree more at high elevation than at 10 degrees.

    python scripts/ground_check.py --freqs 3.525 7.025 14.025 28.025 --radials 64 --length 10 --wire 0.0005 --eps 13 --sig 0.008
No other repo file is needed: copy it to the new project and give it that site's radials and soil. Takes about a minute per frequency."""
import argparse, math, numpy as np


def vertical(f, n, length, wire, hr, hub=0.11):
    """GW lines: a quarter-wave vertical of 1 mm radius, and n radials, all hr above the ground.
    Segments are graded: short where the radials meet the feed, up to 0.6 m or 1/20 wavelength farther out."""
    lam = 299.792458 / f; h = lam / 4; far = min(0.6, lam / 20); W = []
    add = lambda p, q, ns, r: W.append((len(W) + 1, max(1, ns), p[0], p[1], p[2] + hr, q[0], q[1], q[2] + hr, r))
    add((0, 0, 0), (0, 0, 0.05), 1, 0.001)              # feed: one segment, the vertical's own radius. 6 mm here gave an average gain of 1.5
    add((0, 0, 0.05), (0, 0, 0.5), 6, 0.001); add((0, 0, 0.5), (0, 0, h), math.ceil((h - 0.5) / min(0.15, lam / 40)), 0.001)
    for i in range(n):
        s, c = math.sin(2 * math.pi * i / n), math.cos(2 * math.pi * i / n)
        for a, b, m, r in ((0, hub, hub, max(wire, 0.0015)), (hub, 0.56, 0.15, wire), (0.56, length, far, wire)):
            add((a * s, a * c, 0), (b * s, b * c, 0), math.ceil((b - a) / m - 1e-6), r)
    return W


def solve(W, gn, f):
    """gain[theta 0..90, phi 0..355 step 5] (dBi) and feed impedance. gn: (iperf, nradl, eps, sig, radial length, radial radius)"""
    import PyNEC
    c = PyNEC.nec_context(); g = c.get_geometry()
    for w in W: g.wire(w[0], w[1], *w[2:8], w[8], 1.0, 1.0)
    c.geometry_complete(-1 if gn[0] == 2 else 1); c.set_extended_thin_wire_kernel(True)
    c.gn_card(gn[0], gn[1], gn[2], gn[3], gn[4], gn[5], 0, 0)
    c.ex_card(0, 1, 1, 0, 1.0, 0.0, 0, 0, 0, 0); c.fr_card(0, 1, f, 0); c.rp_card(0, 91, 72, 1, 0, 0, 0, 0.0, 0.0, 1.0, 5.0, 0, 0)
    G = np.array(c.get_radiation_pattern(0).get_gain_tot()).reshape((91, 72), order="F")
    return G, complex(np.ravel(c.get_input_parameters(0).get_impedance())[0])


def avg_gain(G):
    """average over the upper hemisphere, as a fraction of the power fed in; half weight on the horizon row"""
    th = np.radians(np.arange(91)); w = np.sin(th); w[-1] *= 0.5; p = 10 ** (G / 10)
    return float((p * w[:, None]).sum() * math.radians(1) * math.radians(5) / (4 * math.pi))


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--freqs", type=float, nargs="+", required=True, help="MHz")
    a.add_argument("--radials", type=int, required=True); a.add_argument("--length", type=float, required=True, help="m")
    a.add_argument("--wire", type=float, required=True, help="radial wire radius, m")
    a.add_argument("--eps", type=float, required=True); a.add_argument("--sig", type=float, required=True, help="S/m")
    a.add_argument("--heights", type=float, nargs="+", default=[0.01, 0.02, 0.05], help="radial heights to try, m")
    o = a.parse_args(); EL = (5, 10, 30, 60); bad = []
    print("%8s  %-14s %-18s %s" % ("MHz", "ground", "Z (ohm)", "  ".join("%5d deg" % e for e in EL)))
    for f in o.freqs:
        rows = [("screen", vertical(f, 0, 0, 0, 0.0), (0, o.radials, o.eps, o.sig, o.length, o.wire), 1.0)]
        for hr in o.heights: rows.append(("wires %2.0f mm" % (1e3 * hr), vertical(f, o.radials, o.length, o.wire, hr), (2, 0, o.eps, o.sig, 0, 0), None))
        agt = avg_gain(solve(vertical(f, o.radials, o.length, o.wire, o.heights[0]), (1, 0, 0, 0, 0, 0), f)[0])
        if not 0.9 <= agt <= 1.1: bad.append("%.3f MHz: average gain %.3f, outside 0.9-1.1" % (f, agt))
        for name, W, gn, norm in rows:
            G, z = solve(W, gn, f); k = 10 * math.log10(norm or agt)
            print("%8.3f  %-14s %-18s %s" % (f, name, "%.1f %+.1fj" % (z.real, z.imag), "  ".join("%+8.2f" % (G[90 - e].mean() - k) for e in EL)), flush=True)
        print("%8.3f  average gain test %.3f (wires at %.0f mm over perfect ground)" % (f, agt, 1e3 * o.heights[0]))
    for b in bad: print("FAIL", b)
    raise SystemExit(bool(bad))
