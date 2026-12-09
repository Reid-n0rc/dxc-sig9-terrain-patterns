"""openEMS on the real slope and on flat ground against NEC -> ../data/slope_compare.json, slope_compare.md. Run after openems_results.py.
NEC versions, all from ../data (one rebuild.py run):
  flat    corrected.npz  <band>_flat      flat ground, explicit radials
  bluff   refined.npz    ab_<band>        the published terrain result, with its distant-horizon loss added back (openEMS has none)
  plane   mesa_grids.npz ab_<band>        reflecting plane 8 m lower in every direction
The terrain effect is slope minus flat inside one engine. Nothing is fitted or shifted.
TURN holds the mesh-turn test results (tests/ref_site.py, tests/compare_site.py): update it when the mesh, box or site changes."""
import paths, hashlib, json, numpy as np
paths.terrain()
from terrain_w import kedge
from model2 import BANDS
O = json.load(open("openems_results.json")); R, ELS, AZS, DX = O["r"], O["els"], np.array(O["azs"]), O["dx"]
C, RF, M = (np.load("../data/%s.npz" % f) for f in ("corrected", "refined", "mesa_grids")); F = dict(BANDS)
def tocomp(g):
    """raw [theta, phi] -> [elevation, compass azimuth], as scripts/pipeline.py"""
    o = np.full((90, 360), -99.); ip = np.arange(360)
    for it in range(90): o[min(90 - it, 89), (90 - ip) % 360] = g[it]
    return o
TURN = {"80": None, "40": 0.51, "30": 0.54, "20": 0.20, "17": 0.20, "15": 0.17, "12": 0.18, "10": 0.18, "6": None}   # largest change at 10 deg when the mesh is turned on the real terrain (30 m: larger of its neighbours 8.1 and 11.9 MHz)
E4 = (5, 10, 15, 20); rms = lambda v: float(np.sqrt(np.mean(np.square(v)))); out, md = {}, []
def nec(b):
    K = kedge(299.792458 / F[b]); return {"flat": C[b + "_flat"], "bluff": RF["ab_" + b] + K, "plane": tocomp(M["ab_" + b])}
for b in F:
    s = R.get("ab_slope_" + b); f = R.get("ab_flat_" + b)
    if not s: continue
    N = nec(b); d = dict(Z_slope=s["Z"], Z_flat=f["Z"] if f else None, turn=TURN[b], dx={}, ring={})
    for n, az in DX.items():
        g = lambda r: [r["cuts"][n][ELS.index(e)] for e in E4]
        d["dx"][n] = dict(slope=g(s), flat=g(f) if f else None, outside=s["outside"][n], **{"nec_" + k: [float(v[e, az]) for e in E4] for k, v in N.items()})
    so = np.array(s["ring"])
    for k, v in N.items(): q = so - v[10, AZS]; d["ring"]["slope-" + k] = dict(mean=float(q.mean()), rms=rms(q - q.mean()), max=float(np.abs(q - q.mean()).max()))
    if f:
        fo = np.array(f["ring"]); q = fo - N["flat"][10, AZS]; d["ring"]["flat-flat"] = dict(mean=float(q.mean()), rms=rms(q - q.mean()), max=float(np.abs(q - q.mean()).max()))
        t = so - fo; d["ring"]["terrain_oems"] = dict(mean=float(t.mean()), min=float(t.min()), max=float(t.max()))
        d["ring"]["swing"] = dict(slope=float(so.max() - so.min()), flat=float(fo.max() - fo.min()), nec_flat=float(np.ptp(N["flat"][10, AZS])), terrain=float(t.max() - t.min()), az_max=int(AZS[t.argmax()]), az_min=int(AZS[t.argmin()]))
        d["terrain_dx"] = {n: dict(oems=[a - c for a, c in zip(d["dx"][n]["slope"], d["dx"][n]["flat"])], bluff=[a - c for a, c in zip(d["dx"][n]["nec_bluff"], d["dx"][n]["nec_flat"])], plane=[a - c for a, c in zip(d["dx"][n]["nec_plane"], d["dx"][n]["nec_flat"])], engine=[a - c for a, c in zip(d["dx"][n]["flat"], d["dx"][n]["nec_flat"])]) for n in DX}
        d["plot_terrain"] = dict(oems=t.tolist(), bluff=(N["bluff"] - N["flat"])[10, AZS].tolist(), plane=(N["plane"] - N["flat"])[10, AZS].tolist())
        for k in ("bluff", "plane"): u = (N[k] - N["flat"])[10, AZS]; d["ring"]["terrain_%s_vs_oems" % k] = dict(rms=rms(u - t), mean=float((u - t).mean()))
    d["closer"] = min(("flat", "bluff"), key=lambda k: rms(so - N[k][10, AZS])); d["rms_abs"] = {k: rms(so - v[10, AZS]) for k, v in N.items()}
    EL = [e for e in ELS if e <= 30]; d["plot"] = dict(azs=AZS.tolist(), els=EL, ring=dict(slope=s["ring"], flat=f["ring"] if f else None, **{"nec_" + k: v[10, AZS].tolist() for k, v in N.items()}),
        cut={n: dict(slope=[s["cuts"][n][ELS.index(e)] for e in EL], flat=[f["cuts"][n][ELS.index(e)] for e in EL] if f else None, **{"nec_" + k: v[EL, az].tolist() for k, v in N.items()}) for n, az in DX.items() if n in ("EU", "JA")})
    out[b] = d
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
json.dump(dict(bearing=O["bearing"], inputs=O["inputs"], made_from={f: sha(f) for f in ("openems_results.json", "../data/corrected.npz", "../data/refined.npz", "../data/mesa_grids.npz", "../data/terrain_profiles.npz")}, els=E4, limits=O["limits"], r=out), open("../data/slope_compare.json", "w"), indent=1)
st = lambda b: "not tested" if TURN[b] is None else ("within 0.3 dB (%.2f)" % TURN[b] if TURN[b] <= .3 else "OUTSIDE 0.3 dB (%.2f)" % TURN[b])
def row(x, keys): return " | ".join("n/a" if x.get(k) is None else " / ".join("%+.1f" % v for v in x[k]) for k in keys)
for n, az in DX.items():
    if n not in ("EU", "JA"): continue
    md += ["", "**As built, toward %s (%d°): gain in dBi at 5° / 10° / 15° / 20°**" % (n, az), "", "| Band | Mesh-turn test at 10° | openEMS slope | openEMS flat | NEC flat | NEC bluff method | NEC lowered plane |", "|---|---|---|---|---|---|---|"]
    for b, d in out.items():
        x = d["dx"][n]; md.append("| %s m | %s | %s | %s | %s |" % (b, st(b), row({"s": x["slope"]}, ["s"]), row({"f": x["flat"]}, ["f"]), row({k: x["nec_" + k] for k in ("flat", "bluff", "plane")}, ["flat", "bluff", "plane"])))
md += ["", "**Around the compass at 10°: openEMS slope minus each NEC version (mean, then RMS about the mean, dB)**", "", "| Band | minus NEC flat | minus NEC bluff method | minus NEC lowered plane | Closer in absolute RMS (flat or bluff) | Feed impedance, openEMS slope |", "|---|---|---|---|---|---|"]
for b, d in out.items(): md.append("| %s m | " % b + " | ".join("%+.1f, %.1f" % (d["ring"]["slope-" + k]["mean"], d["ring"]["slope-" + k]["rms"]) for k in ("flat", "bluff", "plane")) + " | %s (%.1f vs %.1f) | %.0f%+.0fj |" % (d["closer"], d["rms_abs"]["flat"], d["rms_abs"]["bluff"], *d["Z_slope"]))
if any("terrain_oems" in d["ring"] for d in out.values()):
    md += ["", "**Terrain effect at 10° (slope minus flat), around the compass (dB)**", "", "| Band | openEMS: mean | openEMS: range | NEC bluff method minus openEMS: mean, RMS | NEC lowered plane minus openEMS: mean, RMS |", "|---|---|---|---|---|"]
    for b, d in out.items():
        r = d["ring"]
        if "terrain_oems" in r: md.append("| %s m | %+.1f | %+.1f to %+.1f | %+.1f, %.1f | %+.1f, %.1f |" % (b, r["terrain_oems"]["mean"], r["terrain_oems"]["min"], r["terrain_oems"]["max"], r["terrain_bluff_vs_oems"]["mean"], r["terrain_bluff_vs_oems"]["rms"], r["terrain_plane_vs_oems"]["mean"], r["terrain_plane_vs_oems"]["rms"]))
if any("terrain_dx" in d for d in out.values()):
    fm = lambda v: " / ".join("%+.1f" % x for x in v)
    for n, az in DX.items():
        if n not in ("EU", "JA"): continue
        md += ["", "**Terrain effect toward %s (%d°) at 5° / 10° / 15° / 20° (dB): slope minus flat**" % (n, az), "", "| Band | Mesh-turn test at 10° | openEMS (modelled directly) | NEC bluff method | NEC lowered plane |", "|---|---|---|---|---|"]
        for b, d in out.items():
            if "terrain_dx" in d: x = d["terrain_dx"][n]; md.append("| %s m | %s | %s | %s | %s |" % (b, st(b), fm(x["oems"]), fm(x["bluff"]), fm(x["plane"])))
    md += ["", "**Engine disagreement on flat ground: openEMS flat minus NEC flat**", "", "| Band | Around the compass at 10°: mean | RMS about the mean | Largest | Toward EU at 5/10/15/20° | Toward JA at 5/10/15/20° | Z openEMS flat |", "|---|---|---|---|---|---|---|"]
    for b, d in out.items():
        if "flat-flat" in d["ring"]: r = d["ring"]["flat-flat"]; md.append("| %s m | %+.1f | %.1f | %.1f | %s | %s | %.0f%+.0fj |" % (b, r["mean"], r["rms"], r["max"], fm(d["terrain_dx"]["EU"]["engine"]), fm(d["terrain_dx"]["JA"]["engine"]), *d["Z_flat"]))
    md += ["", "**Swing around the compass at 10° (highest minus lowest, dB)**", "", "| Band | openEMS slope | openEMS flat (antenna and leg alone) | NEC flat | Terrain effect (slope minus flat) | Terrain effect: highest at / lowest at |", "|---|---|---|---|---|---|"]
    for b, d in out.items():
        if "swing" in d["ring"]: w = d["ring"]["swing"]; md.append("| %s m | %.1f | %.1f | %.1f | %.1f | %d° / %d° |" % (b, w["slope"], w["flat"], w["nec_flat"], w["terrain"], w["az_max"], w["az_min"]))
open("slope_compare.md", "w").write("\n".join(md) + "\n"); print("\n".join(md))
