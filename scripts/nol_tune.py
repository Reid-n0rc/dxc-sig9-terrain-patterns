import numpy as np, re, json
from nol import deck_nol, el as el0   # reuse variant deck; el0 has 30m=6.74
from model2 import run, getZ, BANDS
el=dict(el0)
for b,f in [("30",10.110),("20",14.025),("17",18.080),("12",24.895),("10",28.025)]:
    L0=el[b]; best=None
    for s in np.linspace(0.90,1.18,10):
        el[b]=L0*s; r,x=getZ(run("nol"+b,deck_nol(f,el)))
        score=abs(x)+(0 if r<120 else 1000)
        if best is None or score<best[0]: best=(score,L0*s,r,x)
    el[b]=best[1]
    print("no-L %sm tuned L=%.3f Z=%.1f%+.1fj"%(b,best[1],best[2],best[3]))
out={}
for b,f in [("30",10.110),("20",14.025),("17",18.080),("15",21.025),("12",24.895),("10",28.025),("6",50.095)]:
    txt=run("nol"+b,deck_nol(f,el)); r,x=getZ(txt)
    g=np.full((90,360),-99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+",txt,re.M):
        it=int(round(float(mm.group(1)))); ip=int(round(float(mm.group(2))))
        if 0<=it<90 and 0<=ip<360: g[it,ip]=float(mm.group(5))
    pk=np.unravel_index(np.argmax(g),g.shape)
    print("no-L FINAL %3sm Z=%7.1f%+7.1fj  g@10el %5.1f..%5.1f  peak %4.1f dBi @el%d"%(
        b,r,x,g[80].min(),g[80].max(),g[pk],90-pk[0]))
    out[b]=dict(g10min=float(g[80].min()),g10max=float(g[80].max()),Z=(r,x),peak=float(g[pk]),pkel=int(90-pk[0]))
json.dump(out,open("nol.json","w"))
json.dump(el,open("nol_el.json","w"))
