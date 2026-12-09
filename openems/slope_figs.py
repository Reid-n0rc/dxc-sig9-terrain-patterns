"""Figures for the slope comparison, from ../data/slope_compare.json only -> ../figs/oems_terrain.png (terrain effect at 10 deg),
oems_ring.png (10 deg around the compass), oems_cuts_EU.png and oems_cuts_JA.png (2 to 30 deg toward Europe and Japan). Bands outside the mesh-turn limit or untested are marked in the panel title.
Draws the openEMS flat curve only when that run is in the results."""
import paths, hashlib, json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
J = json.load(open("../data/slope_compare.json")); R = J["r"]; SUR, INK, INK2, GRD = "#fcfcfb", "#0b0b0b", "#52514e", "#dddcd7"
COL = {"slope": ("#0b0b0b", "-", 1.8, "openEMS, real slope"), "flat": ("#0b0b0b", ":", 1.4, "openEMS, flat"), "nec_flat": ("#2a78d6", "-", 1.2, "NEC, flat"), "nec_bluff": ("#eb6834", "-", 1.2, "NEC, bluff method")}
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRD, "figure.facecolor": SUR, "axes.facecolor": SUR})
def tag(b): t = R[b]["turn"]; return "%s m" % b + ("  (mesh-turn test not run)" if t is None else "  (outside limit: %.2f dB)" % t if t > .3 else "")
def panels(n): f, ax = plt.subplots(2, 4, figsize=(13, 6.2), sharex=True); return f, ax.ravel()[:n]
B = list(R); f, ax = panels(len(B))
for a, b in zip(ax, B):
    p = R[b]["plot"]
    for k, (c, ls, lw, lab) in COL.items():
        if p["ring"].get(k) is not None: a.plot(p["azs"], p["ring"][k], color=c, ls=ls, lw=lw, label=lab)
    for n, az in (("EU", 40), ("JA", 325)): a.axvline(az, color=GRD, lw=.8); a.text(az, a.get_ylim()[1], n, ha="center", va="bottom", fontsize=7.5, color=INK2)
    a.axvline(J["bearing"], color=GRD, lw=.8, ls="--"); a.set_title(tag(b), fontsize=9, loc="left"); a.grid(color=GRD, lw=.4); a.set_xticks(range(0, 361, 90))
f.legend(*ax[0].get_legend_handles_labels(), frameon=False, fontsize=8, loc="upper right", ncol=4); f.supxlabel("Compass bearing, degrees true (dashed: 80 m leg)", color=INK2, fontsize=9); f.supylabel("Gain at 10° elevation, dBi", color=INK2, fontsize=9)
f.tight_layout(rect=(0, 0, 1, .96)); f.savefig("../figs/oems_ring.png", dpi=150); plt.close(f)
for n in ("EU", "JA"):
    f, ax = panels(len(B))
    for a, b in zip(ax, B):
        p = R[b]["plot"]
        for k, (c, ls, lw, lab) in COL.items():
            if p["cut"][n].get(k) is not None: a.plot(p["els"], p["cut"][n][k], color=c, ls=ls, lw=lw, label=lab)
        a.set_title(tag(b), fontsize=9, loc="left"); a.grid(color=GRD, lw=.4); a.axvspan(5, 20, color=GRD, alpha=.25, lw=0)
    f.legend(*ax[0].get_legend_handles_labels(), frameon=False, fontsize=8, loc="upper right", ncol=4); f.supxlabel("Elevation, degrees (shaded: the range the mesh-turn test covers)", color=INK2, fontsize=9); f.supylabel("Gain toward %s, dBi" % n, color=INK2, fontsize=9)
    f.tight_layout(rect=(0, 0, 1, .96)); f.savefig("../figs/oems_cuts_%s.png" % n, dpi=150); plt.close(f)
if all("plot_terrain" in R[b] for b in B):
    f, ax = panels(len(B))
    for a, b in zip(ax, B):
        p = R[b]["plot_terrain"]; az = R[b]["plot"]["azs"]
        a.plot(az, p["oems"], color="#0b0b0b", lw=1.8, label="openEMS: slope minus flat"); a.plot(az, p["bluff"], color="#eb6834", lw=1.2, label="NEC: bluff method minus flat"); a.axhline(0, color=INK2, lw=.6)
        for n, z in (("EU", 40), ("JA", 325)): a.axvline(z, color=GRD, lw=.8); a.text(z, a.get_ylim()[1], n, ha="center", va="bottom", fontsize=7.5, color=INK2)
        a.set_title(tag(b), fontsize=9, loc="left"); a.grid(color=GRD, lw=.4); a.set_xticks(range(0, 361, 90))
    f.legend(*ax[0].get_legend_handles_labels(), frameon=False, fontsize=8, loc="upper right", ncol=4); f.supxlabel("Compass bearing, degrees true", color=INK2, fontsize=9); f.supylabel("Terrain effect at 10° elevation, dB", color=INK2, fontsize=9)
    f.tight_layout(rect=(0, 0, 1, .96)); f.savefig("../figs/oems_terrain.png", dpi=150); plt.close(f)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); OUT = ["ring", "cuts_EU", "cuts_JA"] + (["terrain"] if all("plot_terrain" in R[b] for b in B) else [])
json.dump(dict(drawn_from=sha("../data/slope_compare.json"), drawn_by=sha("slope_figs.py"), figures={k: sha("../figs/oems_%s.png" % k) for k in OUT}), open("slope_figs.json", "w"), indent=1)      # check_repo.py compares these
print("wrote ../figs/oems_ring.png, oems_cuts_EU.png, oems_cuts_JA.png" + (", oems_terrain.png" if all("plot_terrain" in R[b] for b in B) else ""))
