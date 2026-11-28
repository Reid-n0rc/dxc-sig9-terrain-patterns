import math, os, re, subprocess, numpy as np

EXE = r"C:\4nec2\exe"; OUT = r"C:\4nec2\out"
def bu(b): r=math.radians(b); return (math.sin(r), math.cos(r))
PLATE=0.35; RW=0.0005; B80=323.0
BANDS=[("80",3.525),("40",7.025),("30",10.110),("20",14.025),("17",18.080),
       ("15",21.025),("12",24.895),("10",28.025),("6",50.095)]
# element lengths (mutable during tuning)
EL = {"10":2.45,"12":2.78,"20":4.82,"17":3.83,"40":11.15,"80":19.5}
TUNE = {"80":"80","40":"40","20":"20","17":"17","12":"12","10":"10"}  # band->element

def segs(L,f,per=15,mn=1,mx=60):
    lam=299.792458/f
    return max(mn,min(mx,int(math.ceil(L/(lam/per)))))

def deck(f, el):
    W=[]
    W.append((0,0,0,0,0,PLATE,PLATE,0.005))
    for key,ob in [("10",0),("12",90),("20",270),("17",180)]:
        L=el[key]; ux,uy=bu(ob)
        W.append((0,0,PLATE,0.2*ux,0.2*uy,PLATE+L,L,RW))
    ux,uy=bu(45)
    up=min(8.65, el["40"])  # vertical part capped at pole top
    top=(0.2*ux,0.2*uy,PLATE+up)
    W.append((0,0,PLATE,top[0],top[1],top[2],up,RW))
    fb=el["40"]-up
    if fb>0.05:
        dz=math.sqrt(max(fb*fb-0.15*0.15,0.01))
        W.append((top[0],top[1],top[2],top[0]+0.15*ux,top[1]+0.15*uy,top[2]-dz,fb,RW))
    ux,uy=bu(B80)
    vlen=5.0-PLATE; hlen=el["80"]-vlen
    bend=(0.3*ux,0.3*uy,5.0)
    W.append((0,0,PLATE,bend[0],bend[1],bend[2],vlen,RW))
    W.append((bend[0],bend[1],bend[2],bend[0]+hlen*ux,bend[1]+hlen*uy,5.0,hlen,RW))
    L=["CM DXC Sig9 + 80m invL","CE"]
    for i,(x1,y1,z1,x2,y2,z2,ln,rr) in enumerate(W,1):
        ns=1 if i==1 else segs(ln,f)
        L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f"%(i,ns,x1,y1,z1,x2,y2,z2,rr))
    L+=["GE 1","EK 0","GN 0 64 0 0 13.0 0.008 10.0 0.0005",
        "EX 0 1 1 0 1.0 0.0","FR 0 1 0 0 %.4f 0"%f,
        "RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    return "\n".join(L)+"\n"

def run(name, text):
    open(os.path.join(OUT,name+".inp"),"w").write(text)
    open(os.path.join(EXE,"dxcrun.tmp"),"w").write("..\out\%s.inp\n..\out\%s.out\n"%(name,name))
    if os.path.exists(os.path.join(OUT,name+".out")): os.remove(os.path.join(OUT,name+".out"))
    subprocess.run([os.path.join(EXE,"nec2dxs5k0.exe")],stdin=open(os.path.join(EXE,"dxcrun.tmp")),
                   cwd=EXE,capture_output=True,timeout=300)
    return open(os.path.join(OUT,name+".out")).read()

def getZ(txt):
    m=re.search(r"ANTENNA INPUT PARAMETERS.*?\n(?:.*\n){3}\s*1\s+1\s+(.*)",txt)
    n=re.findall(r"-?\d\.\d+E[+-]\d+",m.group(1))
    return float(n[4]),float(n[5])

results={}
for b,f in BANDS:
    el=dict(EL)
    if b in TUNE:
        key=TUNE[b]
        # secant iterations on reactance
        L0=el[key]; txt=run("dxc"+b,deck(f,el)); r0,x0=getZ(txt)
        L1=L0*(1.04 if x0<0 else 0.96)
        for it in range(6):
            el[key]=L1; txt=run("dxc"+b,deck(f,el)); r1,x1=getZ(txt)
            if abs(x1)<4.0: break
            if x1==x0: break
            L2=L1-x1*(L1-L0)/(x1-x0)
            L2=max(L1*0.85,min(L1*1.15,L2))
            L0,x0,L1=L1,x1,L2
        print("band %s tuned %s-el to %.3fm  Z=%.1f%+.1fj"%(b,key,el[key],r1,x1))
        results[b]=(el[key],r1,x1)
    else:
        txt=run("dxc"+b,deck(f,el)); r,x=getZ(txt)
        print("band %s (ATU band, as-built)  Z=%.1f%+.1fj"%(b,r,x))
        results[b]=(None,r,x)
import json; json.dump(results,open("tuned.json","w"))
