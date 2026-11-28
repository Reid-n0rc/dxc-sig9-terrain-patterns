import numpy as np, re, json
from model2 import *
# variant: no 80m inv-L, stock 30m element in its place
AZ["30"]=AZ.pop("80") if "80" in AZ else 323
def deck_nol(f, el):
    W=[((0,0,0),(0,0,PLATE),PLATE,0.005)]
    for key in ["10","12","17","20","30"]:
        for p0,p1,d in elem_path(key,el[key]): W.append((p0,p1,d,RW))
    pp=elem_path("40",el["40"]); tot=0; W40=[]
    for p0,p1,d in pp:
        if p1[2]<=9.0+1e-6: W40.append((p0,p1,d)); tot+=d; last=p1
        else:
            t=(9.0-p0[2])/(p1[2]-p0[2]); pe=(p0[0]+t*(p1[0]-p0[0]),p0[1]+t*(p1[1]-p0[1]),9.0)
            dd=math.dist(p0,pe); W40.append((p0,pe,dd)); tot+=dd; last=pe
            break
    fb=el["40"]-tot
    for w in W40: W.append((w[0],w[1],w[2],RW))
    if fb>0.05:
        ux,uy=bu(AZ["40"]); dz=math.sqrt(max(fb*fb-0.15**2,0.01))
        W.append((last,(last[0]+0.15*ux,last[1]+0.15*uy,last[2]-dz),fb,RW))
    L=["CM Sig9 NO 80m L, stock 30m el","CE"]
    for i,(p0,p1,ln,rr) in enumerate(W,1):
        ns=1 if i==1 else segs(ln,f)
        L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f"%(i,ns,p0[0],p0[1],p0[2],p1[0],p1[1],p1[2],rr))
    L+=["GE 1","EK 0","GN 0 64 0 0 13.0 0.008 10.0 0.0005","EX 0 1 1 0 1.0 0.0",
        "FR 0 1 0 0 %.4f 0"%f,"RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    return "\n".join(L)+"\n"
if __name__=="__main__":
    el=json.load(open("final_el.json")); el["30"]=6.74
    res={}
    for b,f in [("30",10.110),("20",14.025),("17",18.080),("15",21.025),("12",24.895),("10",28.025),("6",50.095)]:
        txt=run("nol"+b,deck_nol(f,el)); r,x=getZ(txt)
        g=np.full((90,360),-99.)
        for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+",txt,re.M):
            it=int(round(float(mm.group(1)))); ip=int(round(float(mm.group(2))))
            if 0<=it<90 and 0<=ip<360: g[it,ip]=float(mm.group(5))
        # gain at 10 deg el (theta=80), average + max over az; and at az EU(40deg->phi=50/5=10)
        g10=g[80]
        res[b]=dict(Z=(r,x), g10max=float(g10.max()), g10min=float(g10.min()))
        print("no-L %3sm Z=%7.1f%+7.1fj  g@10el: %5.1f..%5.1f dBi (was lumpy with L)"%(b,r,x,g10.min(),g10.max()))
    np.save("nol_g10.npy", np.array([0]))
    json.dump(res,open("nol.json","w"))
