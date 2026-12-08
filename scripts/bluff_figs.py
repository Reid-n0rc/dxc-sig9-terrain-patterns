import numpy as np, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt
import os

d=np.load("lidar_dem.npz")
dem,x0,y0,res=d["dem"],float(d["x0"]),float(d["y0"]),float(d["res"])
ny,nx=dem.shape; SX,SY=340630.2,4319903.7
idx=distance_transform_edt(~np.isfinite(dem),return_distances=False,return_indices=True)
demf=dem[tuple(idx)]
jx=int((SX-x0)/res); jy=int((SY-y0)/res); z0=demf[jy,jx]
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
plt.rcParams.update({"font.size":11,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})

def prof(b,dmax=300,step=2):
    ux,uy=math.sin(math.radians(b)),math.cos(math.radians(b))
    ds=np.arange(0,dmax,step)
    zs=np.array([demf[int(round((SY+r*uy-y0)/res)),int(round((SX+r*ux-x0)/res))] for r in ds])
    return ds,zs

# FIG 1: cross sections
fig,ax=plt.subplots(figsize=(7.8,4.4),facecolor=SUR); ax.set_facecolor(SUR)
zone=lambda f,e: max(4/math.tan(math.radians(e)),299.79/f/(4*math.sin(math.radians(e))**2))
for k,(b,f) in enumerate([("10 m",28.025),("20 m",14.025)]):      # centre of the reflection zone at 10 deg
    d0=zone(f,10); ax.axvline(d0,color=INK2,lw=1,ls=":"); ax.text(d0+3,237.2,"%s reflects\nnear here at 10°"%b,color=INK2,fontsize=8)
for b,c,lab in [(325,"#eb6834","325° — toward JA (the bluff)"),(40,"#2a78d6","40° — toward EU"),(150,"#1baf7a","150° — toward SA (rising)")]:
    ds,zs=prof(b); ax.plot(ds,zs,color=c,lw=2.2,label=lab)
# antenna stick
ax.plot([0,0],[z0,z0+9],color=INK,lw=2.5)
ax.plot([0],[z0+9],marker="v",color=INK,ms=5)
ax.annotate("Sig 9\n(9 m)",xy=(2,z0+7),fontsize=8.5,color=INK)
ax.set_xlim(-8,300); ax.set_ylim(236,264)
ax.set_xlabel("distance from antenna base (m)"); ax.set_ylabel("ground elevation (m ASL)")
ax.set_title("LiDAR cross-sections — the antenna sits on the brink",color=INK,fontsize=12,pad=26)
ax.grid(color=GRID,lw=0.6); ax.legend(frameon=False,fontsize=9,loc="lower left",bbox_to_anchor=(0,1.0),ncol=4)
for s in ["top","right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figs/bluff_sections.png",dpi=110,facecolor=SUR); plt.close(fig)

# FIG 2: relief map +-200m
W=100  # cells = 200m
sub=demf[jy-W:jy+W, jx-W:jx+W]
# hillshade
gy,gx=np.gradient(sub,res)
az,alt=math.radians(315),math.radians(45)
slope=np.pi/2-np.arctan(np.hypot(gx,gy)); aspect=np.arctan2(-gx,gy)
hs=np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-aspect)
fig,ax=plt.subplots(figsize=(6.4,6.4),facecolor=SUR)
ext=[-W*res,W*res,-W*res,W*res]
ax.imshow(hs,cmap="gray",extent=ext,origin="lower",alpha=0.45)
im=ax.imshow(sub,cmap="viridis",extent=ext,origin="lower",alpha=0.55)
cs=ax.contour(sub,levels=np.arange(238,262,2),extent=ext,origin="lower",colors="k",linewidths=0.4,alpha=0.5)
ax.clabel(cs,fontsize=6.5,fmt="%d")
ax.plot(0,0,marker="*",ms=16,color="#e34948",mec="white",mew=1.2)
for b,lab,c in [(325,"JA","#eb6834"),(40,"EU","#2a78d6"),(150,"SA","#1baf7a")]:
    ux,uy=math.sin(math.radians(b)),math.cos(math.radians(b))
    ax.annotate("",xy=(ux*110,uy*110),xytext=(ux*35,uy*35),
                arrowprops=dict(arrowstyle="->",color=c,lw=2))
    ax.text(ux*130,uy*130,lab,color=c,fontsize=11,fontweight="bold",ha="center",va="center")
ax.set_xlabel("east (m)"); ax.set_ylabel("north (m)")
ax.set_title("2 m LiDAR relief around the antenna (★)\ncontours every 2 m",color=INK,fontsize=11)
fig.colorbar(im,ax=ax,shrink=0.75,label="elevation (m ASL)")
fig.tight_layout(); fig.savefig("figs/bluff_map.png",dpi=110,facecolor=SUR); plt.close(fig)

# FIG 3: drop at 60m vs bearing (polar)
bs=np.arange(0,360,10)
drops=[]
for b in bs:
    ds,zs=prof(b,80)
    drops.append(z0-zs[np.argmin(np.abs(ds-60))])
drops=np.array(drops)
fig=plt.figure(figsize=(5.6,5.8),facecolor=SUR)
ax=fig.add_subplot(projection="polar",facecolor=SUR)
ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
th=np.radians(bs)
colors=["#eb6834" if v>3 else ("#1baf7a" if v<-3 else "#b9b7b0") for v in drops]
ax.bar(th,np.clip(drops,0,None),width=np.radians(9),color=colors,edgecolor=SUR,linewidth=1)
ax.bar(th,np.clip(-drops,0,None),width=np.radians(9),color=colors,alpha=0.35,edgecolor=SUR,linewidth=1)
for b in [325,40]:
    ax.plot([math.radians(b)]*2,[0,9],ls="--",color=INK2,lw=1)
ax.text(math.radians(325),9.7,"JA",color=INK2,fontsize=9,ha="center")
ax.text(math.radians(40),9.7,"EU",color=INK2,fontsize=9,ha="center")
ax.set_ylim(0,10)
ax.set_title("Ground drop 60 m from the base, by bearing\nsolid = drop below antenna (m); faded = rise",color=INK,fontsize=10.5,pad=18)
fig.tight_layout(); fig.savefig("figs/bluff_arc.png",dpi=110,facecolor=SUR); plt.close(fig)
print("bluff figs done")
