"""NEC-2's two terrain methods, applied to the SAME stepped antenna that openEMS solves -> nec_compare.npz / .json.

  flat_*   NEC-2, flat ground, 64-radial screen
  old_*    the method this site used until 8 December 2026: the antenna raised 8 m on 8 level radials in the air,
           blended with the flat pattern by terrain_w
  new_*    the method behind the current pages: currents of the ground-mounted antenna, reflection from a plane 8 m lower
           (mesa.lower_ground), blended the same way
  edge_*   loss over the distant horizon (dB), already subtracted from old_* and new_*

Grids are [elevation, compass azimuth], dBi. Every model must pass the average gain test (0.9-1.1)."""
import paths; paths.terrain()
import hashlib, json, math, os, numpy as np
import model2 as m, openems_nec as n, openems_geo as g
from mesa import DH, parse_grid, verify
from model2 import run
from pipeline import solve, combine, agt, tocomp
from terrain_w import kedge

def raised(text, f):
    """The earlier construction: everything DH higher, 8 level radials in the air, plain soil below."""
    out, top = [], max(int(l.split()[1]) for l in text.splitlines() if l.startswith("GW"))
    r1 = 4 * g.GAP                                  # first four radial segments match the feed segment
    for l in text.splitlines():
        p = l.split()
        if p[0] == "GW":
            v = [float(q) for q in p[3:10]]; v[2] += DH; v[5] += DH
            out.append("GW %s %s " % (p[1], p[2]) + " ".join("%.5f" % q for q in v))
        elif p[0] == "GN": out.append("GN 0 0 0 0 %.4g %.4g" % (m.G["eps"], m.G["sig"]))
        elif p[0] == "GE":
            for i in range(8):
                a = math.radians(45 * i); s, c = math.sin(a), math.cos(a)
                for k, (p0, p1, ns) in enumerate(((0.0, r1, 4), (r1, 10.0, m.segs(10.0 - r1, f)))):
                    out.append("GW %d %d %.5f %.5f %.5f %.5f %.5f %.5f 0.00080" % (top + 1 + 2 * i + k, ns, p0 * s, p0 * c, DH, p1 * s, p1 * c, DH))
            out.append(l)
        else: out.append(l)
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    os.makedirs("nec_parts", exist_ok=True); code = "".join(open("../scripts/" + f).read() for f in ("mesa.py", "pipeline.py", "terrain_w.py", "pynec_engine.py"))
    m.REFINE = 0.7; O, J = {}, {}          # 12 m and 10 m are not converged at 1.0 (openems_converge.py)
    for c in ("ab", "st"):
        for b, f in m.BANDS:
            if c == "st" and b == "80": continue
            k = c + b; t = n.deck(f, c); part = "nec_parts/%s.npz" % k; key = hashlib.sha256((t + raised(t, f) + code).encode()).hexdigest()
            if os.path.exists(part) and str(np.load(part)["key"]) == key:                  # finished before a restart, same decks
                q = np.load(part); O.update({v + "_" + k: q[v] for v in ("flat", "old", "new", "edge")}); J[k] = json.loads(str(q["info"])); print("%-5s kept" % k, flush=True); continue
            flat, low, z = solve("cmp_" + k, t)
            zero = verify(t, m.read_out("cmp_" + k, t)); r = raised(t, f); a = agt("cmp_r%s_pec" % k, r)
            up = tocomp(parse_grid(run("cmp_r" + k, r)) - 10 * np.log10(a))
            O["flat_" + k], O["old_" + k], O["new_" + k], O["edge_" + k] = flat, combine(flat, up, f), combine(flat, low, f), kedge(299.792458 / f)
            J[k] = dict(Z=[z.real, z.imag], zero_drop_check=zero, raised_avg_gain=a)
            np.savez("nec_parts/tmp.npz", key=key, info=json.dumps(J[k]), **{v: O[v + "_" + k] for v in ("flat", "old", "new", "edge")}); os.replace("nec_parts/tmp.npz", part)
            print("%-5s Z %.0f%+.0fj  zero-drop check %.2f dB  raised average gain %.3f" % (k, z.real, z.imag, zero, a), flush=True)
    np.savez("nec_compare.npz", **O); json.dump(J, open("nec_compare.json", "w"), indent=1); print("COMPLETE")
