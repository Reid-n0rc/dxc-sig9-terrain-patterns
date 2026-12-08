import numpy as np, matplotlib, json
matplotlib.use("Agg")
import matplotlib.pyplot as plt
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
plt.rcParams.update({"font.size":11,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})
C=np.load("refined.npz"); ia=325
F={"80":3.525,"40":7.025,"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}

# Fig 1: elevation response toward JA, all bands
fig,ax=plt.subplots(figsize=(7.6,4.6),facecolor=SUR); ax.set_facecolor(SUR)
ax.axvspan(1,8,color="#2a78d6",alpha=0.08,lw=0)
ax.text(4.4,5.2,"typical JA arrival window",color="#2a78d6",fontsize=8.5,ha="center")
hi={"40":"#2a78d6","15":"#eb6834","6":"#1baf7a","20":"#eda100"}
els=np.arange(90)
for b in ["80","30","17","12","10"]:
    ax.plot(els,C["ab_"+b][:,ia],color="#b9b7b0",lw=1.1)
    ax.annotate(b,(20,C["ab_"+b][20,ia]),color="#8a887f",fontsize=8)
for b,c in hi.items():
    ax.plot(els,C["ab_"+b][:,ia],color=c,lw=2.2,label=f"{b} m")
ax.set_xlim(0,20); ax.set_ylim(-16,9)
ax.set_xlabel("elevation angle (°)"); ax.set_ylabel("gain toward JA, az 325° (dBi)")
ax.set_title("The Japan problem — terrain-corrected gain vs arrival angle",color=INK,fontsize=12)
ax.grid(color=GRID,lw=0.6); ax.legend(frameon=False,fontsize=9,loc="lower right",title="viable bands")
for s in ["top","right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figs/ja_elev.png",dpi=110,facecolor=SUR); plt.close(fig)

# Fig 2: H-pol azimuth at 10deg for 10m & 17m with leg axis
P=np.load("patterns_final.npz")
from model2 import B80
def tocomp(row):
    o=np.zeros(360)
    for ip in range(360): o[(90-ip)%360]=row[ip]
    return o
fig=plt.figure(figsize=(5.8,5.8),facecolor=SUR)
ax=fig.add_subplot(projection="polar",facecolor=SUR)
ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
th=np.radians(np.arange(0,361,1))
for b,c in [("10","#2a78d6"),("17","#eb6834")]:
    h=np.clip(tocomp(P["h"+b][80]),-24,None)
    ax.plot(th,np.append(h,h[:1]),color=c,lw=2,label=f"{b} m H-pol")
ax.plot([np.radians(B80)]*2,[-24,8],color=INK2,lw=1.2,ls="--")
ax.plot([np.radians((B80+180)%360)]*2,[-24,8],color=INK2,lw=1.2,ls="--")
ax.annotate("80 m leg → %.0f°\n(wire axis)"%B80,xy=(np.radians(B80),6),fontsize=8.5,color=INK2,ha="center")
ax.annotate("JA",xy=(np.radians(325),-22),fontsize=10,color="#b23030",ha="center",fontweight="bold")
ax.set_ylim(-24,8); ax.set_yticks([-20,-10,0])
ax.set_title("Horizontally polarised gain from the 80 m leg, %.0f° off Japan\n(flat ground, 10° elevation, dBi)"%abs(B80-325),color=INK,fontsize=11,pad=14)
ax.grid(color=GRID,lw=0.6); ax.legend(loc="lower left",bbox_to_anchor=(-0.14,-0.12),frameon=False,fontsize=9)
fig.tight_layout(); fig.savefig("figs/ja_hpol.png",dpi=110,facecolor=SUR); plt.close(fig)

# Fig 3: fix comparison bars, JA @ 5 deg (AGT-corrected, bluff-refined)
S=np.load("refined.npz")
bands=["30","20","17","15","12","10"]
x=np.arange(len(bands)); w=0.38
fig,ax=plt.subplots(figsize=(7.6,4.0),facecolor=SUR); ax.set_facecolor(SUR)
cfg=[("ab","as built","#2a78d6"),("st","stock (L removed, re-pruned)","#eb6834")]
for i2,(k,lab,c) in enumerate(cfg):
    vals=[float(S[k+"_"+b][5, 325]) for b in bands]
    ax.bar(x+(i2-0.5)*w,vals,w*0.9,label=lab,color=c,edgecolor=SUR,linewidth=2)
    for xx,vv in zip(x+(i2-0.5)*w,vals):
        ax.text(xx,vv+(0.25 if vv>=0 else -0.95),"%+.1f"%vv,ha="center",fontsize=7.2,color=INK2)
ax.axhline(0,color=GRID,lw=1)
ax.set_xticks(x); ax.set_xticklabels([b+" m" for b in bands])
ax.set_ylabel("gain toward JA @ 5° el (dBi)"); ax.set_ylim(-21,6)
ax.set_title("What removing the L does toward Japan",color=INK,fontsize=12)
ax.grid(color=GRID,lw=0.6,axis="y"); ax.legend(frameon=False,fontsize=9,loc="lower right")
for sp in ["top","right"]: ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig("figs/ja_fix.png",dpi=110,facecolor=SUR); plt.close(fig)
print("ja figs done")
