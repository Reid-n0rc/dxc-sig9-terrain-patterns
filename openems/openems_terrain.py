"""NEC-2's terrain method, applied to the SAME stepped antenna that openEMS solves -> nec_compare.npz / .json.

  flat_*   NEC-2, flat ground, 64 explicit radials
  new_*    the method behind the site: currents of the ground-mounted antenna, reflection from a plane 8 m lower
           (mesa.lower_ground), blended with the flat pattern by terrain_w
  edge_*   loss over the distant horizon (dB), already subtracted from new_*

Grids are [elevation, compass azimuth], dBi. Every model must pass the average gain test (0.9-1.1)."""
import paths; paths.nec(); paths.terrain()
import hashlib, json, os, numpy as np
import model2 as m, openems_nec as n
from mesa import verify
from pipeline import solve, combine
from terrain_w import kedge

if __name__ == "__main__":
    os.makedirs("nec_parts", exist_ok=True); code = "".join(open("../scripts/" + f).read() for f in ("mesa.py", "pipeline.py", "terrain_w.py", "pynec_engine.py"))
    m.REFINE = 0.7; O, J = {}, {}          # 12 m and 10 m are not converged at 1.0 (openems_converge.py)
    for c in ("ab", "st"):
        for b, f in m.BANDS:
            if c == "st" and b == "80": continue
            k = c + b; t = n.deck(f, c); part = "nec_parts/%s.npz" % k; key = hashlib.sha256((t + code).encode()).hexdigest()
            if os.path.exists(part) and str(np.load(part)["key"]) == key:                  # finished before a restart, same decks
                q = np.load(part); O.update({v + "_" + k: q[v] for v in ("flat", "new", "edge")}); J[k] = json.loads(str(q["info"])); print("%-5s kept" % k, flush=True); continue
            flat, low, z = solve("cmp_" + k, t)
            zero = verify(t, m.read_out("cmp_" + k, t)); O["flat_" + k], O["new_" + k], O["edge_" + k] = flat, combine(flat, low, f), kedge(299.792458 / f); J[k] = dict(Z=[z.real, z.imag], zero_drop_check=zero)
            np.savez("nec_parts/tmp.npz", key=key, info=json.dumps(J[k]), **{v: O[v + "_" + k] for v in ("flat", "new", "edge")}); os.replace("nec_parts/tmp.npz", part)
            print("%-5s Z %.0f%+.0fj  zero-drop check %.2f dB" % (k, z.real, z.imag, zero), flush=True)
    np.savez("nec_compare.npz", **O); json.dump(J, open("nec_compare.json", "w"), indent=1); print("COMPLETE")
