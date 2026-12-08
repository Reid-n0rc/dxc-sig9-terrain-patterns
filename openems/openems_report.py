"""NEC-2 against openEMS: figures and tables (comparison.json, comparison_tables.md).
Needs openems_results.json (openems_results.py) and nec_compare.npz/.json (openems_terrain.py).
The same distant-horizon loss is subtracted from every terrain result."""
import paths, json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("openems_results.json")); R, ELS, AZS, DX = O["r"], np.array(O["els"]), np.array(O["azs"]), O["dx"]; N = np.load("nec_compare.npz"); NZ = {k: v["Z"] for k, v in json.load(open("nec_compare.json")).items()}
SUR = "#fcfcfb"; INK = "#0b0b0b"; INK2 = "#52514e"; GRD = "#dddcd7"; BL, OR, GR = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({"font.size": 9.5, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRD})
BANDS = ["80", "40", "30", "20", "17", "15", "12", "10", "6"]; NAME = {"ab": "as built", "st": "stock"}; have = lambda k: k in R and "cuts" in R[k]
edge = lambda c, b, az: N["edge_" + c + b][:, az]; C = {}; md = []
for c in ("ab", "st"):
    for b in BANDS:
        if not have("%s_slope_%s" % (c, b)): continue
        s, f = R["%s_slope_%s" % (c, b)], R.get("%s_flat_%s" % (c, b)); d = {"Z_nec": NZ[c + b][:2], "Z_flat": f["Z"] if f else None, "Z_slope": s["Z"]}; i10 = list(ELS).index(10); i5 = list(ELS).index(5)
        for n, az in DX.items():
            k = edge(c, b, az); d[n] = {"old10": float(N["old_" + c + b][10, az]), "new10": float(N["new_" + c + b][10, az]), "new5": float(N["new_" + c + b][5, az]), "slope10": s["cuts"][n][i10] - k[10], "old5": float(N["old_" + c + b][5, az]), "slope5": s["cuts"][n][i5] - k[5], "necflat10": float(N["flat_" + c + b][10, az]), "flat10": f["cuts"][n][i10] if f else None, "outside": [v - k[10] for v in s["outside"][n]]}
        if f: q = np.array(f["ring"]) - N["flat_" + c + b][10, AZS]; d["engine_rms"] = float(np.sqrt((q**2).mean())); d["engine_max"] = float(np.abs(q).max())
        ring = np.array(s["ring"]) - edge(c, b, AZS)[10]
        for m in ("old", "new"): q = N[m + "_" + c + b][10, AZS] - ring; d[m + "_rms"], d[m + "_mean"] = float(np.sqrt((q**2).mean())), float(q.mean())
        C[c + "_" + b] = d
json.dump(C, open("comparison.json", "w"), indent=1); z = lambda v: "n/a" if v is None else "%.0f %s j%.0f" % (v[0], "+" if v[1] >= 0 else "-", abs(v[1]))
for c in ("ab", "st"):
    B = [b for b in BANDS if c + "_" + b in C]
    if not B: continue
    md += ["", "**%s: do the engines agree on flat ground?**" % NAME[c].capitalize(), "", "| Band | NEC-2 Z | openEMS Z | openEMS Z on slope | Gain difference at 10°, RMS over compass | Largest |", "|---|---|---|---|---|---|"]
    for b in B: d = C[c + "_" + b]; md.append("| %s m | %s | %s | %s | %s | %s |" % (b, z(d["Z_nec"]), z(d["Z_flat"]), z(d["Z_slope"]), *("%.1f dB" % d[k] if k in d else "n/a" for k in ("engine_rms", "engine_max"))))
    for el in ("10", "5"):
        md += ["", "**%s: gain at %s° (dBi): NEC raised and blended / NEC lowered plane / openEMS real slope**" % (NAME[c].capitalize(), el), "", "| Band | " + " | ".join(DX) + " |", "|---|" + "---|" * len(DX)]
        for b in B: md.append("| %s m | " % b + " | ".join("%+.1f / %+.1f / **%+.1f**" % tuple(C[c + "_" + b][n][k + el] for k in ("old", "new", "slope")) for n in DX) + " |")
    md += ["", "**%s: each NEC terrain method minus openEMS on the slope, 10°, around the compass (dB)**" % NAME[c].capitalize(), "", "| Band | Raised: mean | Raised: RMS | Lowered plane: mean | Lowered plane: RMS |", "|---|---|---|---|---|"]
    for b in B: d = C[c + "_" + b]; md.append("| %s m | %+.1f | %.1f | %+.1f | %.1f |" % (b, d["old_mean"], d["old_rms"], d["new_mean"], d["new_rms"]))
open("comparison_tables.md", "w").write("\n".join(md) + "\n")
def style(a): a.set_facecolor(SUR); a.grid(color=GRD, lw=0.5); [a.spines[k].set_visible(False) for k in ("top", "right") if k in a.spines]
for c in ("ab", "st"):
    B = [b for b in BANDS if c + "_" + b in C]
    if not B: continue
    f, ax = plt.subplots(1, 2, figsize=(11, 4.6), facecolor=SUR, sharey=True)
    for a, n, t in zip(ax, ("EU", "JA"), ("Europe (40°)", "Japan (325°)")):
        y = np.arange(len(B))[::-1]; o = [C[c + "_" + b][n]["old10"] for b in B]; s = [C[c + "_" + b][n]["slope10"] for b in B]; w_ = [C[c + "_" + b][n]["new10"] for b in B]; a.hlines(y, np.min([o, s, w_], 0), np.max([o, s, w_], 0), color=INK2, lw=1.2); a.scatter(w_, y, s=60, color=GR, marker="D", edgecolor=SUR, lw=1.5, zorder=3, label="NEC-2, lowered plane"); a.scatter(o, y, s=60, color=OR, edgecolor=SUR, lw=1.5, zorder=3, label="NEC-2, raised and blended"); a.scatter(s, y, s=60, color=BL, marker="s", edgecolor=SUR, lw=1.5, zorder=3, label="openEMS, real slope"); a.set_yticks(y, [b + " m" for b in B]); a.set_title("Toward " + t); a.set_xlabel("gain at 10° elevation (dBi)"); style(a)
    f.legend(*ax[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False); f.suptitle(" "); f.tight_layout(); f.savefig("../figs/oems_gain_%s.png" % c, dpi=120, facecolor=SUR); plt.close(f)
    f, ax = plt.subplots(3, 3, figsize=(11, 11.5), facecolor=SUR, subplot_kw=dict(projection="polar")); th = np.radians(np.append(AZS, 360)); w = lambda v: np.clip(np.append(v, v[0]), -20, None)
    for a in ax.flat: a.axis("off")
    for a, b in zip(ax.flat, B):
        a.axis("on"); K = N["edge_" + c + b][10, AZS]; a.set_theta_zero_location("N"); a.set_theta_direction(-1)
        a.plot(th, w(N["old_" + c + b][10, AZS]), color=OR, lw=1.6, ls="--", label="NEC-2, raised and blended"); a.plot(th, w(N["new_" + c + b][10, AZS]), color=GR, lw=1.4, ls=":", label="NEC-2, lowered plane"); a.plot(th, w(np.array(R["%s_slope_%s" % (c, b)]["ring"]) - K), color=BL, lw=2, label="openEMS, real slope"); a.set_ylim(-20, 10); a.set_yticks([-20, -10, 0, 10]); a.tick_params(labelsize=7); a.set_title(b + " m", pad=10); a.set_facecolor(SUR); a.grid(color=GRD, lw=0.5)
    f.legend(*ax.flat[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=11); f.suptitle(" "); f.tight_layout(); f.savefig("../figs/oems_az_%s.png" % c, dpi=105, facecolor=SUR); plt.close(f)
    f, ax = plt.subplots(3, 3, figsize=(11, 9), facecolor=SUR, sharex=True, sharey=True)
    for a in ax.flat: a.axis("off")
    for a, b in zip(ax.flat, B):
        a.axis("on")
        if have("%s_flat_%s" % (c, b)): a.plot(AZS, N["flat_" + c + b][10, AZS], color=OR, lw=1.6, ls="--", label="NEC-2, flat"); a.plot(AZS, R["%s_flat_%s" % (c, b)]["ring"], color=GR, lw=2, label="openEMS, flat")
        a.set_title(b + " m"); style(a); a.set_xlim(0, 360); a.set_xticks([0, 90, 180, 270, 360], ["N", "E", "S", "W", "N"]); a.set_ylim(-20, 8)
    f.supylabel("gain at 10° (dBi)", color=INK2, fontsize=10); f.legend(*ax.flat[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=11); f.suptitle(" "); f.tight_layout(); f.savefig("../figs/oems_check_%s.png" % c, dpi=105, facecolor=SUR); plt.close(f)
print("\n".join(md))
