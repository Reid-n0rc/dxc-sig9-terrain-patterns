"""Straight 9.8 m mesh wire, 0.35 m cells: which factor moves the resonance? NEC free space: 145.6 MHz m at 0.5 mm radius, 139.0 at 70 mm."""
import _paths
from dip import solve
m = .2462
for fe, fm in ((1, 1), (m, 1), (1, m), (m, m)):
    r = solve(0, 0, fe, fm, "s"); print("fe %.3f fm %.3f: f x length %.2f MHz m, R %.1f, slope %.1f ohm/MHz" % (fe, fm, r["f"] * 2 * r["reach"], r["R"], r["slope"]), flush=True)
