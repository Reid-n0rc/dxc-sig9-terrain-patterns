import numpy as np, matplotlib, json
matplotlib.use("Agg")
import matplotlib.pyplot as plt
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
plt.rcParams.update({"font.size":11,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})
C=np.load("corrected.npz"); ia=325//5
F={"80":3.525,"40":7.025,"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}

# Fig 1: elevation response toward JA, all bands
fig,ax=plt.subplots(figsize=(7.6,4.6),facecolor=SUR); ax.set_facecolor(SUR)
ax.axvspan(1,8,color="#2a78d6",alpha=0.08,lw=0)
ax.text(4.4,5.2,"typical JA arrival window",color="#2a78d6",fontsize=8.5,ha="center")
hi={"40":"#2a78d6","15":"#eb6834","6":"#1baf7a","20":"#eda100"}
els=np.arange(90)
for b in ["80","30","17","12","10"]:
    ax.plot(els,C[b+"_corr"][:,ia],color="#b9b7b0",lw=1.1)
    ax.annotate(b,(20,C[b+"_corr"][20,ia]),color="#8a887f",fontsize=8)
for b,c in hi.items():
    ax.plot(els,C[b+"_corr"][:,ia],color=c,lw=2.2,label=f"{b} m")
ax.set_xlim(0,20); ax.set_ylim(-16,6)
ax.set_xlabel("elevation angle (°)"); ax.set_ylabel("gain toward JA, az 325° (dBi)")
ax.set_title("The Japan problem — terrain-corrected gain vs arrival angle",color=INK,fontsize=12)
ax.grid(color=GRID,lw=0.6); ax.legend(frameon=False,fontsize=9,loc="lower right",title="viable bands")
for s in ["top","right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figs/ja_elev.png",dpi=110,facecolor=SUR); plt.close(fig)

# Fig 2: H-pol azimuth at 10deg for 10m & 17m with leg axis
P=np.load("patterns_final.npz")
def tocomp(row):
    o=np.zeros(72)
    for ip in range(72): o[(90-5*ip)%360//5]=row[ip]
    return o
fig=plt.figure(figsize=(5.8,5.8),facecolor=SUR)
ax=fig.add_subplot(projection="polar",facecolor=SUR)
ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
th=np.radians(np.arange(0,365,5))
for b,c in [("10","#2a78d6"),("17","#eb6834")]:
    h=np.clip(tocomp(P["h"+b][80]),-24,None)
    ax.plot(th,np.append(h,h[:1]),color=c,lw=2,label=f"{b} m H-pol")
ax.plot([np.radians(341.2)]*2,[-24,8],color=INK2,lw=1.2,ls="--")
ax.plot([np.radians(161.2)]*2,[-24,8],color=INK2,lw=1.2,ls="--")
ax.annotate("80 m leg → 323°\n(endfire null axis)",xy=(np.radians(341.2),6),fontsize=8.5,color=INK2,ha="center")
ax.annotate("JA",xy=(np.radians(325),-22),fontsize=10,color="#b23030",ha="center",fontweight="bold")
ax.set_ylim(-24,8); ax.set_yticks([-20,-10,0])
ax.set_title("Long-wire nulls of the 80 m leg sit 16° off Japan\n(H-pol gain @ 10° elevation, dBi)",color=INK,fontsize=11,pad=14)
ax.grid(color=GRID,lw=0.6); ax.legend(loc="lower left",bbox_to_anchor=(-0.14,-0.12),frameon=False,fontsize=9)
fig.tight_layout(); fig.savefig("figs/ja_hpol.png",dpi=110,facecolor=SUR); plt.close(fig)

# Fig 3: fix comparison bars, JA @ 5 deg
V=json.load(open("ja_variants.json"))
bands=["30","20","17","15","12","10"]
x=np.arange(len(bands)); w=0.26
fig,ax=plt.subplots(figsize=(7.6,4.0),facecolor=SUR); ax.set_facecolor(SUR)
cfg=[("asbuilt","as built (L on 323°)","#2a78d6"),("noL","80 m L disconnected","#eb6834"),("legS","L re-aimed south","#1baf7a")]
for i,(k,lab,c) in enumerate(cfg):
    vals=[V[b][k]["ja5"] for b in bands]
    bars=ax.bar(x+(i-1)*w,vals,w*0.92,label=lab,color=c,edgecolor=SUR,linewidth=2)
    for xx,vv in zip(x+(i-1)*w,vals):
        ax.text(xx,vv+(0.25 if vv>=0 else -0.95),f"{vv:+.1f}",ha="center",fontsize=7.2,color=INK2)
ax.axhline(0,color=GRID,lw=1)
ax.set_xticks(x); ax.set_xticklabels([b+" m" for b in bands])
ax.set_ylabel("gain toward JA @ 5° el (dBi)"); ax.set_ylim(-11,3)
ax.set_title("What fixes Japan — three configurations compared",color=INK,fontsize=12)
ax.grid(color=GRID,lw=0.6,axis="y"); ax.legend(frameon=False,fontsize=9,loc="lower right")
for s in ["top","right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figs/ja_fix.png",dpi=110,facecolor=SUR); plt.close(fig)
print("ja figs done")
