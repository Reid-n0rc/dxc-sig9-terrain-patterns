"""Is a band's openEMS-NEC pattern difference on flat ground a frequency offset? Three estimates that must agree before saying so:
1 the frequency scale that lays NEC's impedance curve on openEMS's, 2 where NEC's reactance equals openEMS's at the band frequency,
3 the NEC frequency whose 10 degree ring is closest in shape to openEMS's. Reads only saved files.
  python offset.py 10 28.025 27.6 29.0 sweep_10.json sweep_10fine.json      python offset.py 12 24.895 24.6 25.2 sweep_12.json"""
import _paths
import json, sys, numpy as np
b, fc, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); O = json.load(open("../openems_results.json")); AZ = np.array(O["azs"]); o = np.array(O["r"]["ab_flat_" + b]["ring"]); zb = complex(*O["r"]["ab_flat_" + b]["Z"])
Zo = json.load(open("oems_flat_z.json")); fo = np.array(Zo["f"]); zo = np.array(Zo["re"]) + 1j * np.array(Zo["im"])
N = sorted({r[0]: r for s in sys.argv[5:] for r in json.load(open(s))}.values()); fn = np.array([r[0] for r in N]); zn = np.array([r[1] + 1j * r[2] for r in N])
zi = np.interp(fc, fo, zo.real) + 1j * np.interp(fc, fo, zo.imag); print("openEMS %s m at %.3f MHz: Z %.1f%+.1fj (its saved sweep gives %.1f%+.1fj there)" % (b, fc, zb.real, zb.imag, zi.real, zi.imag))
if abs(zi - zb) > 2: raise SystemExit("the saved sweep does not pass through the band impedance: wrong band frequency or wrong file")
def cross(f, z):
    x = z.imag; return ["%s %.3f" % ("series" if x[i] < 0 else "anti", f[i] - x[i] * (f[i+1] - f[i]) / (x[i+1] - x[i])) for i in range(len(f) - 1) if x[i] * x[i+1] < 0 and f[i+1] - f[i] < .11]
k = (fo >= fn.min()) & (fo <= fn.max()); print("reactance zero crossings, MHz: openEMS %s | NEC %s" % (cross(fo[k], zo[k]), cross(fn, zn)))
G = lambda z: (z - 50) / (z + 50); fit = []
for s in np.arange(.99, 1.0101, .0005):
    kk = (fo >= lo) & (fo <= hi) & (fo * s >= fn.min()) & (fo * s <= fn.max()); zz = np.interp(fo[kk] * s, fn, zn.real) + 1j * np.interp(fo[kk] * s, fn, zn.imag); fit.append((float(np.sqrt(np.mean(abs(G(zz) - G(zo[kk])) ** 2))), round(float(s), 4)))
e0 = [e for e, s in fit if s == 1.][0]; e1, s1 = min(fit); print("1 impedance curves %.1f-%.1f MHz: misfit %.3f unshifted, lowest %.3f with NEC's frequency x %.4f (within 20%% of lowest: %s)" % (lo, hi, e0, e1, s1, [s for e, s in fit if e < 1.2 * e1]))
near = [i for i in range(len(fn) - 1) if (zn[i].imag - zb.imag) * (zn[i+1].imag - zb.imag) <= 0 and abs(fn[i] / fc - 1) < .02]
for i in near: f = fn[i] + (zb.imag - zn[i].imag) * (fn[i+1] - fn[i]) / (zn[i+1].imag - zn[i].imag); print("2 NEC reactance equals openEMS's (%.1f ohm) at %.3f MHz: %+.2f%%" % (zb.imag, f, (f / fc - 1) * 100))
rows = [(r[0], (o - np.array(r[3])).mean(), (o - np.array(r[3])).std(), abs(o - np.array(r[3]) - (o - np.array(r[3])).mean()).max()) for r in N]
i0 = int(np.argmin([abs(r[0] - fc) for r in rows])); i = int(np.argmin([r[2] for r in rows]))
for tag, j in (("nearest solved", i0), ("closest shape ", i)): print("3 %s: NEC at %.3f MHz (%+.2f%%): openEMS - NEC at 10 deg mean %+.2f dB, shape RMS %.2f, largest %.2f" % (tag, rows[j][0], (rows[j][0] / fc - 1) * 100, *rows[j][1:]))
eu, ja = int(np.where(AZ == 40)[0][0]), int(np.where(AZ == 325)[0][0]); print("NEC gain at 10 deg, not normalised (MHz: Europe / Japan): " + ", ".join("%.2f: %.1f / %.1f" % (r[0], r[3][eu], r[3][ja]) for r in N if abs(r[0] / fc - 1) < .012 and round(r[0] * 100) % 4 == 0))
