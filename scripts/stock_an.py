import numpy as np, matplotlib, json
matplotlib.use("Agg")
import matplotlib.pyplot as plt
G=np.load("stock_grids.npz"); T=np.load("terrain_profiles.npz")
bands=["40","30","20","17","15","12","10","6"]
F={"40":7.025,"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}
AZT=T["az"]; R=T["r"]; prof=T["prof"]; hor=T["hor_s"]; dhor=T["dhor_s"]; z0=float(T["z0"])
m=R<=500
slope=np.degrees(np.arctan((prof[:,m]-z0)@R[m]/(R[m]@R[m])))
shift=np.clip(-slope,0,3.0); els=np.arange(90)
def _shift360(sh72):
    """interpolate the 5-deg downslope tilt credit onto 1-deg bins and smooth,
    so it cannot introduce azimuthal steps (it is a smooth terrain quantity)."""
    import numpy as _np
    f = _np.arange(360) / 5.0
    i0 = _np.floor(f).astype(int) % 72; i1 = (i0 + 1) % 72; w = f - _np.floor(f)
    out = (1 - w) * sh72[i0] + w * sh72[i1]
    k = _np.exp(-0.5 * (_np.arange(-10, 11) / 3.5) ** 2); k /= k.sum()
    return _np.convolve(_np.concatenate([out[-10:], out, out[:10]]), k, mode="valid")
shift=_shift360(shift)
def tocomp(g):
    o=np.full((90,360),-99.)
    for it in range(90):
        e=min(90-it,89)
        for ip in range(360): o[e,(90-ip)%360]=g[it,ip]
    return o
from terrain_w import kedge
def Jk(nu):
    L=np.zeros_like(nu); mm=nu>-0.78
    L[mm]=6.9+20*np.log10(np.sqrt((nu[mm]-0.1)**2+1)+nu[mm]-0.1)
    return np.clip(L,0,25)
corr={}; flat={}
for b in bands:
    lam=299.792458/F[b]; K=kedge(lam); g=tocomp(G[b]); gc=np.empty_like(g)
    for ia in range(360):
        gt=np.interp(np.clip(els+shift[ia],0,89),els,g[:,ia])
        gc[:,ia]=gt-K[:, ia]
    corr[b]=gc; flat[b]=g
np.savez("stock_corrected.npz",**{b+"_corr":corr[b] for b in bands},**{b+"_flat":flat[b] for b in bands})
from provenance import stamp; stamp("stock_corrected.npz",inputs=["stock_grids.npz","terrain_profiles.npz"])
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
C={"EU":"#2a78d6","JA":"#eb6834","SA":"#1baf7a","VK":"#eda100"}
DXAZ={"EU":40,"JA":325,"SA":150,"VK":250}
plt.rcParams.update({"font.size":11,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})
rows=[]
for b in bands:
    g=corr[b]; gf=flat[b]
    fig,ax=plt.subplots(figsize=(7.2,4.4),facecolor=SUR); ax.set_facecolor(SUR)
    ax.plot(els,np.max(gf,axis=1),color=INK2,lw=1.4,ls="--",label="flat-ground (best az)")
    for k,azd in DXAZ.items():
        ax.plot(els,g[:,azd],color=C[k],lw=2,label=f"{k} path (az {azd}°)")
    ax.set_xlim(0,60); ax.set_ylim(-20,12)
    ax.set_xlabel("elevation angle (°)"); ax.set_ylabel("gain (dBi)")
    ax.set_title(f"{b} m — {F[b]:.3f} MHz   STOCK config, elevation (terrain-corrected)",color=INK,fontsize=12)
    ax.grid(color=GRID,lw=0.6); ax.legend(frameon=False,fontsize=9,loc="lower right")
    for s in ["top","right"]: ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(f"figs/sel_{b}.png",dpi=110,facecolor=SUR); plt.close(fig)
    fig=plt.figure(figsize=(5.6,5.6),facecolor=SUR)
    ax=fig.add_subplot(projection="polar",facecolor=SUR)
    ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
    th=np.radians(np.arange(0,361,1))
    w=lambda a: np.append(a,a[:1])
    ax.plot(th,w(np.clip(gf[10],-20,None)),color=INK2,lw=1.3,ls="--",label="flat ground")
    ax.plot(th,w(np.clip(g[10],-20,None)),color="#2a78d6",lw=2.2,label="with terrain")
    ax.set_ylim(-21,12)
    rings=list(range(-21,13,3))
    ax.set_yticks(rings)
    ax.set_yticklabels(["%+d"%r if r%6==0 else "" for r in rings],fontsize=6.5)
    ax.set_rlabel_position(22.5)
    for r in rings:
        if r==0:
            ax.plot(np.radians(np.arange(0,361,2)),[0]*181,color=INK2,lw=0.9,alpha=0.8,zorder=1)
    ax.set_title(f"{b} m — STOCK, azimuth @ 10° el (dBi)",color=INK,fontsize=11,pad=16)
    ax.grid(color=GRID,lw=0.6); ax.legend(loc="lower left",bbox_to_anchor=(-0.12,-0.12),frameon=False,fontsize=9)
    fig.tight_layout(); fig.savefig(f"figs/saz_{b}.png",dpi=110,facecolor=SUR); plt.close(fig)
    pk=np.unravel_index(np.argmax(gf),gf.shape)
    r={"band":b,"pk":round(float(gf[pk]),1),"pkel":int(pk[0])}
    for k,azd in DXAZ.items(): r[k+"10"]=round(float(g[10,azd]),1)
    rows.append(r); print(r)
json.dump(rows,open("stock_summary.json","w"))
