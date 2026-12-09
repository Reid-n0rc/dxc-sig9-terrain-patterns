"""How far NEC-2's answers still move as segments shrink (stepped antenna, flat ground) -> nec_converge.json"""
import paths; paths.nec()
import json, model2 as m, openems_nec as n, pynec_engine as pe
O = {}
for c in ("ab", "st"):
    for b, f in m.BANDS:
        if c == "st" and b == "80": continue
        for r in (1.0, 0.7, 0.5):
            m.REFINE = r; z = pe.feed_z(n.deck(f, c)); O.setdefault(c + b, {})[str(r)] = [z.real, z.imag]
        print("%-5s" % (c + b), "  ".join("x%s %.0f%+.0fj" % (r, *v) for r, v in O[c + b].items()), flush=True)
json.dump(O, open("nec_converge.json", "w"), indent=1)
