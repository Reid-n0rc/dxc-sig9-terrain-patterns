import math, os, re, subprocess, json, numpy as np
from check_continuity import check
import pynec_engine
EXE=r"C:\4nec2\exe"
NEC2DXS=os.path.exists(os.path.join(EXE,"nec2dxs5k0.exe"))   # else PyNEC
OUT=r"C:\4nec2\out" if NEC2DXS else "necout"
def bu(b): r=math.radians(b); return (math.sin(r),math.cos(r))
PLATE=0.35; RW=0.0008
B80=345.6       # 80 m leg bearing, deg true. The ONLY place to set it. Not yet measured.
BANDS=[("80",3.525),("40",7.025),("30",10.110),("20",14.025),("17",18.080),
       ("15",21.025),("12",24.895),("10",28.025),("6",50.095)]
# Six equally spaced plate positions, counted from the 80 m L so that the L's
# riser and its horizontal leg always share one bearing (no kink at the bend).
SLOT={"80":0,"30":0,"10":60,"12":120,"17":180,"20":240,"40":300}
PLATE_R=0.08                    # radius at which elements bolt to the plate
NFEED=4                         # segments in the ground-to-plate feed wire
MAXSEG=0.25                     # longest segment (m); keeps junction ratios < 5:1
MINTAIL=0.10                    # shorter leftover tails join the wire below

def segs(L,f,per=15,mn=1,mx=2000):
    lam=299.792458/f; return max(mn,min(mx,int(math.ceil(L/min(lam/per,MAXSEG)-1e-9))))

def feed_wire():
    return ((0,0,0),(0,0,PLATE),PLATE,RW)

def spoke(key,b80=B80):
    """hub to plate edge. Without it every element leaves one point at a few
    degrees to its neighbours, which NEC-2 solves badly (average gain 1.4-2.2)."""
    ux,uy=bu(b80+SLOT[key]); return ((0,0,PLATE),(PLATE_R*ux,PLATE_R*uy,PLATE),PLATE_R,RW)

def elem_path(key,L,b80=B80):
    """Wires of one element, L metres from the plate edge up the spreader
    fan-out; returns list of (p1,p2,len)"""
    ux,uy=bu(b80+SLOT[key])
    path=[(PLATE_R*ux,PLATE_R*uy,PLATE),(0.30*ux,0.30*uy,2.5),(0.35*ux,0.35*uy,5.0),(0.35*ux,0.35*uy,35.0)]
    out=[]; rem=L; p0=path[0]
    for p1 in path[1:]:
        d=math.dist(p0,p1)
        if rem<=d+MINTAIL:
            t=rem/d; pe=tuple(p0[i]+t*(p1[i]-p0[i]) for i in range(3))
            out.append((p0,pe,rem)); return out
        out.append((p0,p1,d)); rem-=d; p0=p1
    return out

def path40(L,b80=B80):
    """40 m element: up to z=9 m, remainder folded back down 0.15 m outboard"""
    out=[]; tot=0
    for p0,p1,d in elem_path("40",L,b80):
        if p1[2]>9.0+1e-6:
            t=(9.0-p0[2])/(p1[2]-p0[2]); p1=tuple(p0[i]+t*(p1[i]-p0[i]) for i in range(3)); d*=t
        out.append((p0,p1,d)); tot+=d
        if p1[2]>=9.0-1e-6: break
    fb=L-tot
    if fb>0.2:
        ux,uy=bu(b80+SLOT["40"]); x,y,z=out[-1][1]
        out.append(((x,y,z),(x+0.15*ux,y+0.15*uy,z-math.sqrt(fb*fb-0.15**2)),fb))
    return out

def path80(L,b80=B80):
    """80 m inverted-L: up to the 5 m spreader, then horizontal on bearing b80"""
    out=elem_path("80",L,b80)[:2]; ux,uy=bu(b80)
    hl=L-sum(w[2] for w in out); x,y,z=out[-1][1]
    out.append(((x,y,z),(x+hl*ux,y+hl*uy,z),hl)); return out

def write_deck(title,f,elements,b80=B80):
    """elements: list of (key, wires). Order: feed, element wires, then spokes."""
    W=[feed_wire()]+[w+(RW,) for k,ws in elements for w in ws]+[spoke(k,b80) for k,ws in elements]
    L=["CM "+title,"CE"]
    for i,(p0,p1,ln,rr) in enumerate(W,1):
        ns=NFEED if i==1 else segs(ln,f)
        L.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f"%
                 (i,ns,p0[0],p0[1],p0[2],p1[0],p1[1],p1[2],rr))
    L+=["GE 1","EK 0","GN 0 64 0 0 13.0 0.008 10.0 0.0005",
        "EX 0 1 1 0 1.0 0.0","FR 0 1 0 0 %.4f 0"%f,
        "RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    return "\n".join(L)+"\n"

def asbuilt_elements(el,b80=B80):
    return [(k,elem_path(k,el[k],b80)) for k in ["10","12","17","20"]]+\
           [("40",path40(el["40"],b80)),("80",path80(el["80"],b80))]

def deck(f,el,b80=B80):
    return write_deck("DXC Sig9 spreader geom + 80m invL, leg %.1f deg"%b80,f,asbuilt_elements(el,b80),b80)

ENGINE_MSG=re.compile(r"^.*(?:\bERROR\b|FAULTY|IMPOSSIBLE|EXCEED|STEP SIZE LIMITED|WARNING).*$",re.M|re.I)

def solve_4nec2(name):
    with open(os.path.join(EXE,"dxcrun.tmp"),"w") as fh:
        fh.write("..\\out\\%s.inp\n..\\out\\%s.out\n"%(name,name))
    with open(os.path.join(EXE,"dxcrun.tmp")) as fh:
        p=subprocess.run([os.path.join(EXE,"nec2dxs5k0.exe")],stdin=fh,
                         cwd=EXE,capture_output=True,text=True,errors="replace",timeout=600)
    said=((p.stdout or "")+(p.stderr or "")).strip()[-500:]
    if p.returncode: print("WARNING %s: engine exit code %s: %s"%(name,p.returncode,said))
    return said

def read_out(name,text):
    """Output of an earlier run(), only if it was solved from exactly this deck."""
    with open(os.path.join(OUT,name+".inp")) as fh: was=fh.read()
    if was!=text: raise RuntimeError("%s.out was solved from a different deck; re-run the solve"%name)
    with open(os.path.join(OUT,name+".out"),errors="replace") as fh: return fh.read()

def run(name,text):
    """Check, solve and return the NEC output. Prints every warning; raises on a
    broken deck, an engine error or incomplete output, so nothing fails silently."""
    os.makedirs(OUT,exist_ok=True); inp=os.path.join(OUT,name+".inp")
    with open(inp,"w") as fh: fh.write(text)
    fails,warns=check(inp)
    for w in warns: print("WARNING %s: %s"%(name,w))
    if fails: raise ValueError("%s: broken geometry: %s"%(name,"; ".join(fails)))
    o=os.path.join(OUT,name+".out")
    if os.path.exists(o): os.remove(o)
    said=solve_4nec2(name) if NEC2DXS else pynec_engine.solve(inp,o)
    if not os.path.exists(o): raise RuntimeError("%s: engine wrote no output: %s"%(name,said))
    with open(o,errors="replace") as fh: txt=fh.read()
    msgs=sorted({m.strip() for m in ENGINE_MSG.findall(txt)})
    for m in msgs: print("ENGINE MESSAGE %s: %s"%(name,m))
    if any(re.search(r"\bERROR\b|FAULTY|IMPOSSIBLE",m,re.I) for m in msgs):
        raise RuntimeError("%s: NEC reported an error: %s"%(name,"; ".join(msgs)))
    rows=len(re.findall(r"^\s+\d+\.\d\d\s+\d+\.\d\d\s+-?\d+\.\d\d\s+-?\d+\.\d\d\s+-?\d+\.\d\d\s",txt,re.M))
    if "ANTENNA INPUT PARAMETERS" not in txt or rows<90*360:
        raise RuntimeError("%s: incomplete NEC output (%d of %d pattern rows)"%(name,rows,90*360))
    return txt

def feed_z(text):
    """Feed impedance only, for tuning loops (no pattern with PyNEC, so ~10x faster)"""
    if NEC2DXS: return complex(*getZ(run("tune",text)))
    return pynec_engine.feed_z(text)

def getZ(txt):
    m=re.search(r"ANTENNA INPUT PARAMETERS.*?\n(?:.*\n){3}\s*1\s+1\s+(.*)",txt)
    n=re.findall(r"-?\d\.\d+E[+-]\d+",m.group(1))
    return float(n[4]),float(n[5])

if __name__=="__main__":
    el={"10":2.45,"12":2.78,"17":3.83,"20":5.02,"40":11.15,"80":19.5}
    # quick sanity at 20m with new geometry
    r,x=getZ(run("dxc20",deck(14.025,el)))
    print("20m with spreader geometry, stock lengths: Z=%.1f%+.1fj"%(r,x))
