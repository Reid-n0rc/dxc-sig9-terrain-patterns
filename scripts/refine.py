"""Blend in the lower-ground (bluff) patterns wherever the reflection zone drops, for both configs,
regenerate all el/az figures, summaries, and CSVs."""
import numpy as np, json, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

T = np.load("terrain_profiles.npz")
AZT, R, prof, hor, dhor, z0 = T["az"], T["r"], T["prof"], T["hor"], T["dhor"], float(T["z0"])
M = np.load("mesa_grids.npz")
C_ab = np.load("corrected.npz")          # as-built, tilt+knife
C_st = np.load("stock_corrected.npz")    # stock, tilt+knife
F = {"80":3.525,"40":7.025,"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}
els = np.arange(90)

def tocomp(g):
    o = np.full((90,360), -99.)
    for it in range(90):
        e = min(90-it, 89)
        for ip in range(360): o[e, (90-ip) % 360] = g[it, ip]
    return o

def Jk(nu):
    L = np.zeros_like(nu); m = nu > -0.78
    L[m] = 6.9 + 20*np.log10(np.sqrt((nu[m]-0.1)**2 + 1) + nu[m] - 0.1)
    return np.clip(L, 0, 25)

def welev(els_):
    """mesa correction applies to low angles only: the valley floor is the
    reflection zone below ~35 deg; near zenith the mesa top (all azimuths
    identical) is the ground that matters. Fade 35..65 deg."""
    w = np.ones_like(els_, dtype=float)
    w[els_ > 35] = np.clip((65 - els_[els_ > 35]) / 30.0, 0, 1)
    return w

from terrain_w import w_mesa, kedge

def refine(cfg_prefix, Cbase, bands):
    out = {}
    for b in bands:
        lam = 299.792458 / F[b]
        WM = w_mesa(4.0, lam); K = kedge(lam)
        mesa = tocomp(M[cfg_prefix + b])
        base = Cbase[b + "_corr"]
        ref = np.array(base)
        for ia in range(360):
            az = ia
            mk = mesa[:, ia] - K[:, ia]
            we = WM[:, ia]
            ref[:, ia] = we * mk + (1 - we) * base[:, ia]
        out[b] = ref
    return out

AB = refine("ab_", C_ab, ["80","40","30","20","17","15","12","10","6"])
ST = refine("st_", C_st, ["40","30","20","17","15","12","10","6"])
np.savez("refined.npz", **{"ab_"+b: AB[b] for b in AB}, **{"st_"+b: ST[b] for b in ST})

from provenance import stamp; stamp("refined.npz",inputs=["corrected.npz","stock_corrected.npz","mesa_grids.npz","terrain_profiles.npz"])
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
C={"EU":"#2a78d6","JA":"#eb6834","SA":"#1baf7a","VK":"#eda100"}
DXAZ={"EU":40,"JA":325,"SA":150,"VK":250}
plt.rcParams.update({"font.size":11,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})

def figs(tag, G, Gflat, title_extra):
    rows=[]
    for b in G:
        g=G[b]; gf=Gflat[b+"_flat"]
        fig,ax=plt.subplots(figsize=(7.2,4.4),facecolor=SUR); ax.set_facecolor(SUR)
        ax.plot(els,np.max(gf,axis=1),color=INK2,lw=1.4,ls="--",label="flat-ground (best az)")
        for k,azd in DXAZ.items():
            ax.plot(els,g[:,azd],color=C[k],lw=2,label=f"{k} path (az {azd}°)")
        ax.set_xlim(0,60); ax.set_ylim(-20,12)
        ax.set_xlabel("elevation angle (°)"); ax.set_ylabel("gain (dBi)")
        ax.set_title(f"{b} m — {F[b]:.3f} MHz   {title_extra} elevation (terrain + bluff refined)",color=INK,fontsize=11.5)
        ax.grid(color=GRID,lw=0.6); ax.legend(frameon=False,fontsize=9,loc="lower right")
        for s in ["top","right"]: ax.spines[s].set_visible(False)
        fig.tight_layout(); fig.savefig(f"figs/{tag}el_{b}.png",dpi=110,facecolor=SUR); plt.close(fig)
        fig=plt.figure(figsize=(5.6,5.6),facecolor=SUR)
        ax=fig.add_subplot(projection="polar",facecolor=SUR)
        ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
        th=np.radians(np.arange(0,361,1))
        w=lambda a: np.append(a,a[:1])
        ax.plot(th,w(np.clip(gf[10],-21,None)),color=INK2,lw=1.3,ls="--",label="flat ground")
        ax.plot(th,w(np.clip(g[10],-21,None)),color="#2a78d6",lw=2.2,label="terrain + bluff")
        ax.set_ylim(-21,12)
        rings=list(range(-21,13,3))
        ax.set_yticks(rings)
        ax.set_yticklabels(["%+d"%r if r%6==0 else "" for r in rings],fontsize=6.5)
        ax.set_rlabel_position(22.5)
        ax.plot(np.radians(np.arange(0,361,2)),[0]*181,color=INK2,lw=0.9,alpha=0.8,zorder=1)
        ax.set_title(f"{b} m — {title_extra} azimuth @ 10° el (dBi)",color=INK,fontsize=11,pad=16)
        ax.grid(color=GRID,lw=0.6); ax.legend(loc="lower left",bbox_to_anchor=(-0.12,-0.12),frameon=False,fontsize=9)
        fig.tight_layout(); fig.savefig(f"figs/{tag}az_{b}.png",dpi=110,facecolor=SUR); plt.close(fig)
        pk=np.unravel_index(np.argmax(gf),gf.shape)
        r={"band":b,"pk":round(float(gf[pk]),1),"pkel":int(pk[0])}
        for k,azd in DXAZ.items():
            r[k+"10"]=round(float(g[10,azd]),1); r[k+"5"]=round(float(g[5,azd]),1)
        rows.append(r); print(tag,r)
    return rows

rows_ab = figs("el_".replace("el_",""), {}, C_ab, "")  # placeholder no-op
# real calls with explicit tags:
rows_ab = figs("", AB, C_ab, "")          # overwrite el_* az_* (as-built)
rows_st = figs("s", ST, C_st, "STOCK,")   # overwrite sel_* saz_* -> names sel_/saz_
json.dump(rows_ab, open("summary.json","w"))
json.dump(rows_st, open("stock_summary.json","w"))
print("refined figs + summaries written")
