import numpy as np, json, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from scipy.ndimage import distance_transform_edt
from pyproj import Transformer
import os

d=np.load("lidar_dem.npz")
dem,x0,y0,res=d["dem"],float(d["x0"]),float(d["y0"]),float(d["res"])
ny,nx=dem.shape; SX,SY=340630.2,4319903.7
idx=distance_transform_edt(~np.isfinite(dem),return_distances=False,return_indices=True)
demf=dem[tuple(idx)]
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
plt.rcParams.update({"font.size":10,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})
t=Transformer.from_crs("EPSG:4326","EPSG:26915",always_xy=True)
def loc(x,y): return x-SX, y-SY
# geometry
mine=json.load(open(r"C:\Users\kc0id\Documents\DXC-Sig9-model\data\parcel_mine.geojson"))["features"][0]["geometry"]
nb=json.load(open(r"C:\Users\kc0id\Documents\DXC-Sig9-model\data\parcels_nearby.geojson"))["features"]
bl=json.load(open(r"C:\Users\kc0id\Documents\DXC-Sig9-model\data\buildings_nearby.geojson"))["features"]
streets=json.load(open(r"C:\Users\kc0id\Documents\DXC-Sig9-model\data\streets_osm.json"))
def rings(geom):
    if geom["type"]=="Polygon": return geom["coordinates"]
    out=[]
    for p in geom["coordinates"]: out+=p
    return out

def draw(W, fname, title, contour_int, label_streets, lw_parcel=2.4):
    jx=int((SX-x0)/res); jy=int((SY-y0)/res); w=int(W/res)
    sub=demf[jy-w:jy+w, jx-w:jx+w]
    gy,gx=np.gradient(sub,res)
    azr,alt=math.radians(315),math.radians(45)
    slope=np.pi/2-np.arctan(np.hypot(gx,gy)); aspect=np.arctan2(-gx,gy)
    hs=np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(azr-aspect)
    fig,ax=plt.subplots(figsize=(7.4,7.4),facecolor=SUR)
    ext=[-W,W,-W,W]
    ax.imshow(hs,cmap="gray",extent=ext,origin="lower",alpha=0.45)
    im=ax.imshow(sub,cmap="viridis",extent=ext,origin="lower",alpha=0.5)
    cs=ax.contour(sub,levels=np.arange(238,262,contour_int),extent=ext,origin="lower",
                  colors="k",linewidths=0.4,alpha=0.5)
    ax.clabel(cs,fontsize=6,fmt="%g")
    # neighbor parcels
    for f in nb:
        for ring in rings(f["geometry"]):
            xs,ys=zip(*[loc(px,py) for px,py in ring])
            ax.plot(xs,ys,color="#ffffff",lw=0.8,alpha=0.85)
    # buildings
    for f in bl:
        for ring in rings(f["geometry"]):
            pts=[loc(px,py) for px,py in ring]
            ax.add_patch(MPoly(pts,closed=True,facecolor="#3b3e45",edgecolor="#1a1b1e",lw=0.5,alpha=0.85))
    # streets
    for wway in streets:
        if wway["hw"] in ("residential","tertiary"):
            pts=[loc(*t.transform(lo,la)) for lo,la in wway["pts"]]
            xs,ys=zip(*pts)
            ax.plot(xs,ys,color="#f0ede4",lw=3.2,alpha=0.95,zorder=3)
            ax.plot(xs,ys,color="#9a938a",lw=0.7,alpha=0.9,zorder=4)
        elif wway["hw"]=="cycleway" and wway["name"]:
            pts=[loc(*t.transform(lo,la)) for lo,la in wway["pts"]]
            xs,ys=zip(*pts)
            ax.plot(xs,ys,color="#8a6d3b",lw=1.4,ls=(0,(4,2)),alpha=0.9,zorder=3)
    if label_streets:
        done=set()
        for wway in streets:
            nm=wway["name"]
            if nm and nm not in done and wway["hw"] in ("residential","tertiary","cycleway"):
                pts=[loc(*t.transform(lo,la)) for lo,la in wway["pts"]]
                mid=pts[len(pts)//2]
                if abs(mid[0])<W*0.92 and abs(mid[1])<W*0.92:
                    ax.annotate(nm,mid,fontsize=7,color="#4a443c",fontweight="bold",
                                ha="center",zorder=6,
                                bbox=dict(fc="#f0ede4",ec="none",alpha=0.75,pad=1.2))
                    done.add(nm)
    # my parcel
    for ring in rings(mine):
        xs,ys=zip(*[loc(px,py) for px,py in ring])
        ax.plot(xs,ys,color="#e34948",lw=lw_parcel,zorder=7)
    # 80m L leg + antenna
    ux,uy=math.sin(math.radians(341.2)),math.cos(math.radians(341.2))
    ax.plot([0,14.8*ux],[0,14.8*uy],color="#eb6834",lw=2,zorder=8)
    ax.plot(0,0,marker="*",ms=15,color="#e34948",mec="white",mew=1.1,zorder=9)
    for b,lab,c in [(323,"JA","#eb6834"),(30,"EU","#2a78d6")]:
        u=(math.sin(math.radians(b)),math.cos(math.radians(b)))
        ax.annotate(lab,(u[0]*W*0.9,u[1]*W*0.9),color=c,fontsize=10,fontweight="bold",ha="center",zorder=9)
    ax.set_xlim(-W,W); ax.set_ylim(-W,W)
    ax.set_xlabel("east (m)"); ax.set_ylabel("north (m)")
    ax.set_title(title,color=INK,fontsize=11)
    fig.colorbar(im,ax=ax,shrink=0.7,label="elevation (m ASL)")
    fig.tight_layout(); fig.savefig(fname,dpi=115,facecolor=SUR); plt.close(fig)
    print("wrote",fname)

draw(170,"figs/plan_area.png",
     "6362 Payne St (red) — streets, parcels, buildings on LiDAR relief\ncontours 2 m · ★ antenna · orange = 80 m L leg (341°)",2,True)
draw(48,"figs/plan_parcel.png",
     "The lot up close — 1 m contours\n★ antenna · orange = 80 m L horizontal leg",1,False,lw_parcel=3.0)
