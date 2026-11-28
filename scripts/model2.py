import math, os, re, subprocess, json, numpy as np
EXE=r"C:\4nec2\exe"; OUT=r"C:\4nec2\out"
def bu(b): r=math.radians(b); return (math.sin(r),math.cos(r))
PLATE=0.35; RW=0.0008; B80=341.2
BANDS=[("80",3.525),("40",7.025),("30",10.110),("20",14.025),("17",18.080),
       ("15",21.025),("12",24.895),("10",28.025),("6",50.095)]
AZ={"10":0,"12":60,"17":120,"20":180,"40":240,"80":B80}

def segs(L,f,per=15,mn=1,mx=60):
    lam=299.792458/f; return max(mn,min(mx,int(math.ceil(L/(lam/per)))))

def elem_path(key,L):
    """piecewise path from plate following spreader fan-out; returns list of (p1,p2,len)"""
    ux,uy=bu(AZ[key])
    wp=[(0.08,PLATE),(0.30,2.5),(0.35,5.0)]   # (radius, height) waypoints
    pts=[(0.0,0.0,PLATE)]
    rem=L; cur=(0.08*ux,0.08*uy,PLATE)
    pts=[(0,0,PLATE)]
    # segment 1: plate->s1 etc. Build full polyline then truncate at length L
    poly=[(0,0,PLATE),(0.08*ux,0.08*uy,PLATE+0.01)]
    poly=[(0,0,PLATE)]
    nodes=[(0.08*ux,0.08*uy,PLATE)]
    # start at plate edge (hub->plate edge negligible), then s1, s2, then vertical up
    start=(0.0,0.0,PLATE)
    path=[start,(0.30*ux,0.30*uy,2.5),(0.35*ux,0.35*uy,5.0),(0.35*ux,0.35*uy,5.0+30.0)]
    out=[]; rem=L; p0=path[0]
    for p1 in path[1:]:
        d=math.dist(p0,p1)
        if rem<=d+1e-9:
            t=rem/d; pe=tuple(p0[i]+t*(p1[i]-p0[i]) for i in range(3))
            out.append((p0,pe,rem)); return out
        out.append((p0,p1,d)); rem-=d; p0=p1
    return out

def deck(f, el, b80=B80):
    W=[((0,0,0),(0,0,PLATE),PLATE,0.005)]
    for key in ["10","12","17","20"]:
        for p0,p1,d in elem_path(key,el[key]): W.append((p0,p1,d,RW))
    # 40m: path up pole; cap vertical at 9.0m then fold back down
    up=[]; L40=el["40"]; vert=min(L40, 0.35+  (2.5-PLATE)+0 ) # compute via path
    pp=elem_path("40",L40)
    tot=0; W40=[]; fold=0
    for p0,p1,d in pp:
        if p1[2]<=9.0+1e-6: W40.append((p0,p1,d)); tot+=d; last=p1
        else:
            # truncate at z=9.0
            t=(9.0-p0[2])/(p1[2]-p0[2]); pe=(p0[0]+t*(p1[0]-p0[0]),p0[1]+t*(p1[1]-p0[1]),9.0)
            dd=math.dist(p0,pe); W40.append((p0,pe,dd)); tot+=dd; last=pe
            break
    fb=L40-tot
    for w in W40: W.append((w[0],w[1],w[2],RW))
    if fb>0.05:
        ux,uy=bu(AZ["40"])
        dz=math.sqrt(max(fb*fb-0.15**2,0.01))
        W.append((last,(last[0]+0.15*ux,last[1]+0.15*uy,last[2]-dz),fb,RW))
    # 80m: up to s2 (5m) then horizontal at bearing b80
    pp=elem_path("80", min(el["80"], 99))
    tot=0; W80=[]
    for p0,p1,d in pp:
        if p1[2]<=5.0+1e-6: W80.append((p0,p1,d)); tot+=d; last=p1
        else: break
    hl=el["80"]-tot
    ux,uy=bu(b80)
    for w in W80: W.append((w[0],w[1],w[2],RW))
    W.append((last,(last[0]+hl*ux,last[1]+hl*uy,5.0),hl,RW))
    L=["CM DXC Sig9 spreader geom + 80m invL","CE"]
    for i,(p0,p1,ln,rr) in enumerate(W,1):
        ns=1 if i==1 else segs(ln,f)
        L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f"%
                 (i,ns,p0[0],p0[1],p0[2],p1[0],p1[1],p1[2],rr))
    L+=["GE 1","EK 0","GN 0 64 0 0 13.0 0.008 10.0 0.0005",
        "EX 0 1 1 0 1.0 0.0","FR 0 1 0 0 %.4f 0"%f,
        "RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    return "\n".join(L)+"\n"

def run(name,text):
    open(os.path.join(OUT,name+".inp"),"w").write(text)
    open(os.path.join(EXE,"dxcrun.tmp"),"w").write("..\out\%s.inp\n..\out\%s.out\n"%(name,name))
    o=os.path.join(OUT,name+".out")
    if os.path.exists(o): os.remove(o)
    subprocess.run([os.path.join(EXE,"nec2dxs5k0.exe")],stdin=open(os.path.join(EXE,"dxcrun.tmp")),
                   cwd=EXE,capture_output=True,timeout=300)
    return open(o).read()

def getZ(txt):
    m=re.search(r"ANTENNA INPUT PARAMETERS.*?\n(?:.*\n){3}\s*1\s+1\s+(.*)",txt)
    n=re.findall(r"-?\d\.\d+E[+-]\d+",m.group(1))
    return float(n[4]),float(n[5])

if __name__=="__main__":
    el={"10":2.45,"12":2.78,"17":3.83,"20":5.02,"40":11.15,"80":19.5}
    # quick sanity at 20m with new geometry
    r,x=getZ(run("dxc20",deck(14.025,el)))
    print("20m with spreader geometry, stock lengths: Z=%.1f%+.1fj"%(r,x))
