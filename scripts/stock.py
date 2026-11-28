import numpy as np, re, json
from nol import deck_nol
from model2 import run, getZ, segs, bu
el=json.load(open("nol_el.json"))   # no-L tuned lengths (30m stock duty restored+tuned)
# tune 40m without the L
L0=el["40"]; best=None
for s in np.linspace(0.94,1.10,7):
    el["40"]=L0*s; r,x=getZ(run("nol40",deck_nol(7.025,el)))
    sc=abs(x)+(0 if r<120 else 1000)
    if best is None or sc<best[0]: best=(sc,L0*s,r,x)
el["40"]=best[1]
print("stock 40m tuned L=%.3f Z=%.1f%+.1fj"%(best[1],best[2],best[3]))
json.dump(el,open("stock_el.json","w"))
def parse_grid(txt):
    g=np.full((90,360),-99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+",txt,re.M):
        it=int(round(float(mm.group(1)))); ip=int(round(float(mm.group(2))))
        if 0<=it<90 and 0<=ip<360: g[it,ip]=float(mm.group(5))
    return g
G={}
for b,f in [("40",7.025),("30",10.110),("20",14.025),("17",18.080),("15",21.025),("12",24.895),("10",28.025),("6",50.095)]:
    txt=run("nol"+b,deck_nol(f,el)); r,x=getZ(txt)
    G[b]=parse_grid(txt)
    print("stock %3sm Z=%7.1f%+7.1fj"%(b,r,x))
np.savez("stock_grids.npz",**G)
