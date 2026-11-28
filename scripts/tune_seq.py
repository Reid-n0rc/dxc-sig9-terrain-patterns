import math, os, re, subprocess, json
exec(open("tune_run.py").read().split("results={}")[0])  # reuse deck/run/getZ/constants

def tune(band, f, key, el):
    L0=el[key]; txt=run("dxc"+band,deck(f,el)); r0,x0=getZ(txt)
    best=(abs(x0),L0,r0,x0)
    L1=L0*(1.05 if x0<0 else 0.95)
    for it in range(10):
        el[key]=L1; txt=run("dxc"+band,deck(f,el)); r1,x1=getZ(txt)
        if abs(x1)<best[0] and r1<300: best=(abs(x1),L1,r1,x1)
        if abs(x1)<3.0 and r1<300: break
        if x1==x0: break
        L2=L1-x1*(L1-L0)/(x1-x0)
        L2=max(L1*0.88,min(L1*1.12,L2))
        L0,x0,L1=L1,x1,L2
    el[key]=best[1]
    return best

# sequential, like a real build: 80 first, then up through the bands
order=[("80",3.525),("40",7.025),("20",14.025),("17",18.080),("12",24.895),("10",28.025)]
el=dict(EL)
for b,f in order:
    ax,L,r,x = tune(b,f,TUNE[b],el)
    print("tuned %sm element -> %.3f m   Z(model)=%.1f%+.1fj"%(b,L,r,x))
print("final lengths:", {k:round(v,3) for k,v in el.items()})
# final runs all bands with final geometry
for b,f in BANDS:
    txt=run("dxc"+b,deck(f,el)); r,x=getZ(txt)
    print("FINAL %3sm  Z=%8.1f%+8.1fj"%(b,r,x))
json.dump({k:el[k] for k in el}, open("final_el.json","w"))
