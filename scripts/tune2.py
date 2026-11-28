import numpy as np, json
from model2 import *
el={"10":2.45,"12":2.78,"17":3.83,"20":5.02,"40":11.15,"80":19.5}
order=[("80",3.525),("40",7.025),("20",14.025),("17",18.080),("12",24.895),("10",28.025)]
for b,f in order:
    L0=el[b]; best=None
    for s in np.linspace(0.92,1.14,8):
        el[b]=L0*s; r,x=getZ(run("dxc"+b,deck(f,el)))
        ok = r<120
        score=abs(x)+(0 if ok else 1000)
        if best is None or score<best[0]: best=(score,L0*s,r,x)
    # refine around best
    Lb=best[1]
    for s in np.linspace(0.97,1.03,5):
        el[b]=Lb*s; r,x=getZ(run("dxc"+b,deck(f,el)))
        score=abs(x)+(0 if r<120 else 1000)
        if score<best[0]: best=(score,Lb*s,r,x)
    el[b]=best[1]
    print("%sm tuned: L=%.3f m  Z=%.1f%+.1fj"%(b,best[1],best[2],best[3]))
print("final:", {k:round(v,3) for k,v in el.items()})
json.dump(el,open("final_el.json","w"))
for b,f in BANDS:
    r,x=getZ(run("dxc"+b,deck(f,el)))
    print("FINAL %3sm Z=%7.1f%+7.1fj"%(b,r,x))
