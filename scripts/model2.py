import functools, math, os, re, subprocess, json, numpy as np
from check_continuity import check
import pair2d, pynec_engine
EXE=r"C:\4nec2\exe"
NEC2DXS=os.path.exists(os.path.join(EXE,"nec2dxs5k0.exe"))   # else PyNEC
JOBS=1 if NEC2DXS else int(os.environ.get("NEC_JOBS","8"))     # parallel solves, about 300 MB each (about 1 GB with halved segments)
def progress(it,total,every=10):
    """pass results through, printing done/total so a long step can be watched"""
    for i,v in enumerate(it,1):
        if i%every==0 or i==total: print("progress %d/%d (%d%%)"%(i,total,100*i//total),flush=True)
        yield v
OUT=r"C:\4nec2\out" if NEC2DXS else "necout"
def bu(b): r=math.radians(b); return (math.sin(r),math.cos(r))
RW=0.0008                       # bare wire of the SG-230, doublet and T models
B80=324.0       # 80 m leg bearing, 324° true, read by the owner with a phone compass 2026-12-08. Set it here and in openems/model2.py.
BANDS=[("80",3.525),("40",7.025),("30",10.110),("20",14.025),("17",18.080),
       ("15",21.025),("12",24.895),("10",28.025),("6",50.095)]

# Signature 9 cut chart, metres: (cut length, fold-back included in it). Confirmed by the owner.
# Source: DX Commander Unified Antenna Kit User Guide V1.31, p8. 80 m: p20.
CHART={"10":(2.50,0.06),"12":(2.83,0.06),"17":(3.86,0.06),"20":(5.78,1.04),
       "30":(7.47,0.78),"40":(11.55,0.0),"80":(19.50,0.06)}
# Plate position in degrees clockwise from the 80 m (or 30 m) element: the Signature 9 (green) ring
# in the same guide, p13, confirmed by the owner. Assumes the drawing is seen from above.
SLOT={"80":0,"30":0,"10":60,"17":120,"40":180,"12":240,"20":300}

# Spreaders from the bottom up: (height, wire radius) in metres. The only place they are set.
# "mk2": DX Engineering's MK2 listing, four of 180 mm and one of 75 mm near the top; that this kit is the MK2
# is assumed. "owner": the owner's first estimate, 9 in for the first two and 6 in above. The wires and radials
# attach INSET inside the edge (owner's estimate, 1/4 in). The four lower spreaders sit on every other mast
# section, but no source gives section lengths, so every height is assumed. The aluminium feed and radial
# plates match the largest spreader (owner), so plate_r() takes their size from this table too.
INSET=0.00635
def spreaders(heights=(1.5,3.2,4.9,7.0,8.2),radii=(0.0900,0.0900,0.0900,0.0900,0.0375),inset=INSET):
    return tuple((z,r-inset) for z,r in zip(heights,radii))
SPREADERS={"mk2":spreaders(),"owner":spreaders((2.4,4.9,7.0),(0.1143,0.1143,0.0762))}

# Every other dimension of the structure, metres. G can be overridden to test an assumption.
G=dict(
 spread=SPREADERS["mk2"],
 gap=0.0508,    # owner's estimate: feed plate 2 in above the radial plate, which lies on the ground (confirmed)
 s40=0.0088,    # owner's estimate: 1/4 in pole tip between the taped 40 m wires, plus one wire diameter
 zp=0.7,        # assumed: the 40 m wire meets the pole this far above the top spreader (half that if it is above 8 m)
 s40b=0.016,    # assumed: spacing of the 40 m pair there, as the pole thickens
 top=9.05,      # guide p21: 9.0-9.2 m
 zl=4.9,        # assumed: the 80 m wire leaves at the second spreader
 fC=1.0, fL=1.0, fR=1.0,   # multipliers on a fold-back's capacitance, inductance and equivalent radius, to test their uncertainty
 rfeed=0.0,     # distance of the feed from the plate centre. The guide draws the socket off centre, between
                # the 20 m and 80/30 m holes; sensitivity.py shows the effect
 a=0.00055,     # derived: radius of the DX10 bundle, 24 strands of 0.20 mm (0.75 mm2)
 b=0.00122,     # wire specification: 2.44 mm outside diameter
 er=3.5,        # assumed: permittivity of the PVC
 eps=13.0, sig=0.008,   # assumed: soil
 hr=0.020,      # modelling choice: NEC-2 can't put wire on or in soil, so the radials and the whole antenna sit this far above it
 nr=64, lr=10.0, rr=0.0005,   # radials: number and length from the owner; bare wire of this radius, straight and even, is assumed
 rseg=0.6)      # longest radial segment (m); also limited to 1/20 wavelength
NSPOKE=12; RSPOKE=0.002; RFEED=0.006    # wires standing in for the solid aluminium plate and feed bolt
# RFEED was 4 mm. With 64 radials at its foot that failed the average gain test on 6 m when the feed is off centre (0.89, 0.88 for stock).
# At 6 mm the worst plate case tested there is 0.91. The normalised gains at 10 degrees moved by less than 0.02 dB.
RPLATE=0.11                     # edge of the radial plate: see radials()
NFEED=4                         # segments in the 0.35 m feed wire of the SG-230 and T models
MAXSEG=0.12                     # longest segment (m) where wires run side by side, 8 cm apart; 0.25 moved 12 m by 0.7 dB
REFINE=1.0                      # multiply every antenna segment length (convergence test)

def segs(L,f,per=15,mn=1,mx=2000):
    lam=299.792458/f; return max(mn,min(mx,int(math.ceil(L/min(lam/per,MAXSEG)-1e-9))))

def insulation():
    """(equivalent radius, series inductance per metre) of a coated thin wire"""
    q=(1-1/G["er"])*math.log(G["b"]/G["a"]); return G["a"]*math.exp(q),2e-7*q

pair_line=functools.lru_cache(None)(pair2d.pair)
def fold(fb=None,f=None):
    """Every fold-back except 40 m lies against its own wire, jackets touching (owner). NEC-2 can't model the PVC between
    them, so a slightly wider pair stands in: (spacing, series H/m, reactance on the bend at f MHz).
    Equal currents: the spacing gives the real pair's capacitance and the series inductance its inductance.
    Opposite currents: the pair is a shorted line, and the bend reactance gives it the real line's impedance.
    The wire radius must stay the same as below the fold. Thinner or thicker wires with the matching spacing are
    equivalent on paper, but NEC-2 is wrong where the radius steps: 20 m moved by up to 2.5%."""
    p=pair_line(G["a"],G["b"],2*G["b"],G["er"]); r=insulation()[0]; R=p["rc"]*G["fR"]; s=R*R/r; l=4e-7*math.log(p["rc"]/p["rm"])
    if fb is None: return s
    w=2e6*math.pi*f; C,Lt=p["Cd"]*G["fC"],p["Ld"]*G["fL"]; X=math.sqrt(Lt/C)*math.tan(w*math.sqrt(Lt*C)*fb)
    u=math.log(s/r); Ln,Cn=4e-7*u+2*l,math.pi*pair2d.EPS0/u; Z=math.sqrt(Ln/Cn)                     # the NEC pair
    return s,l,Z*math.tan(math.atan(X/Z)-w*math.sqrt(Ln*Cn)*fb)-w*2e-7*s*(math.log(2*s/r)-1)         # less the bend's own

def plate_r(): return max(r for z,r in G["spread"])

def plate(b80=B80):
    """rim points of the feed plate"""
    return [(plate_r()*bu(b80+i*360/NSPOKE)[0],plate_r()*bu(b80+i*360/NSPOKE)[1],G["gap"]) for i in range(NSPOKE)]

def fgap(key): return G["s40"] if key=="40" else fold()
def element(key,L,b80=B80):
    """Wires (p0,p1,length,max segment) of one element cut to L metres, fold-back included.
    Segments must be short where another end lies close by: at both ends of a fold-back AND on the wire
    just below it. One 5 cm segment there put 20 m 1.4% low, however fine the fold-back itself was."""
    ux,uy=bu(b80+SLOT[key]); at=lambda r,z:(r*ux,r*uy,z); out=[]; z0,r1=G["gap"],plate_r(); fb=CHART[key][1]
    def add(p,q,ms):
        d=math.dist(p,q)
        if d>1e-6: out.append((p,q,d,ms))
        return q
    Zs,Rs=zip(*(((z0,r1),)+tuple(G["spread"]))); rz=lambda z:float(np.interp(z,Zs,Rs))
    def climb(p,z,ms=MAXSEG):                            # follow the spreaders up to height z
        for q in [q for q in Zs if p[2]+0.05<q<z-0.05]+[z]: p=add(p,at(rz(q),q),ms)
        return p
    def pair(p,q,fine):                                  # one side of a fold-back: fine ends, coarser middle
        d=math.dist(p,q); t=lambda x:tuple(p[i]+(q[i]-p[i])*x/d for i in range(3))
        if d<0.15: return add(p,q,fine)                  # the short end loops
        for e,ms in ((t(0.06),fine),(t(d-0.06),3*fine),(q,fine)): p=add(p,e,ms)
        return p
    p=plate(b80)[SLOT[key]*NSPOKE//360]
    p=add(p,at(rz(z0+0.25),z0+0.25),0.05); p=add(p,at(rz(z0+0.85),z0+0.85),0.12)      # grade up from the plate
    if key=="80":
        p=climb(p,G["zl"]); h=L-fb-sum(w[2] for w in out); x,y,z=p; s=fgap(key); out80=lambda d,dz=0:(x+d*ux,y+d*uy,z-dz)
        p=add(p,out80(h-fb-0.35),0.20)
        for dz,ms in ((0.10,0.05),(0.05,0.02),(0.02,3*s),(0,s)): p=add(p,out80(h-fb-dz),ms)
        p=pair(p,out80(h),s); p=add(p,out80(h,s),s); pair(p,out80(h-fb,s),s)
    elif key=="40":
        s,sb,T,g,zs=G["s40"],G["s40b"],G["top"],0.1,Zs[-1]; zp=zs+(G["zp"] if zs<8 else G["zp"]/2)
        # Nearby wires: segments no longer than the distance between the up and return sides
        near=lambda z:min(MAXSEG,rz(z)+sb/2); below=[z for z in Zs if 5.6<z<zs]
        p=climb(p,5.6); hs=below+[zs]
        for z in hs: p=climb(p,z,near(z))
        p=add(p,at(sb/2,zp),sb); x=sb/2+(s-sb)/2*(T-g-zp)/(T-zp)
        for q in (at(x,T-g),at(s/2,T),at(-s/2,T),at(-x,T-g)): p=add(p,q,s)
        left=L-sum(w[2] for w in out)                    # the rest runs back down the far side, taped to the pole
        for q,ms in [(at(-sb/2,zp),s),(at(-sb/2,zs),sb)]+[(at(-sb/2,a),near(b)) for a,b in zip(below[::-1]+[zs-9 if not below else below[0]-9],hs[::-1])]:
            d=math.dist(p,q); t=min(1,left/d); e=tuple(p[i]+t*(q[i]-p[i]) for i in range(3))
            if left>0.02: p=add(p,e,ms); left-=t*d
    else:                                                # fold-back or end loop, beside the wire toward the pole
        s=fgap(key); zt=z0+L-fb; zb=zt-fb
        p=climb(p,zb-0.35)
        for dz,ms in ((0.10,0.05),(0.05,0.02),(0.02,3*s),(0,s)): p=add(p,at(rz(zb-dz),zb-dz),ms)
        p=pair(p,at(rz(zt),zt),s); p=add(p,at(rz(zt)-s,zt),s); pair(p,at(rz(zb)-s,zb),s)     # the real bend has no length to speak of
    return out

def radials(f,b80=B80,n=None,wire=None):
    """(p0,p1,segments,wire radius) of every radial, at height 0 and joined at the centre. NEC-2's radial-screen shortcut (GN 0 64) is not
    used: it leaves out near-field ground loss and the radials' own effect on the pattern.
    The inner RPLATE m, in thicker wire, stands in for the solid radial plate. It ends just past the real edge, where neighbours are over
    10 mm apart and can't be mistaken for a bad joint. Fewer spokes that branch, or spokes with a rim, came within about 0.25 dB at 10 degrees
    on 12 m, but the rim failed the average gain test on 80 m (1.65): loops that small defeat NEC-2. The joint must stay in the centre.
    Moved 3 cm off it, the average gain reached 28.
    Segments are graded toward the feed. Without that, a 15 m vertical on 3.5 MHz moved by 2 dB and seemed to depend on the height."""
    ms=min(G["rseg"],299.792458/f/20); n=n or G["nr"]; wire=wire or G["rr"]; out=[]
    for i in range(n):
        x,y=bu(b80+330+i*360/n)
        for a,b,m,r in ((0,RPLATE,RPLATE,max(wire,RFEED/4)),(RPLATE,0.56,0.15*REFINE,wire),(0.56,G["lr"],ms*REFINE,wire)):
            out.append(((a*x,a*y,0),(b*x,b*y,0),max(1,math.ceil((b-a)/m-1e-6)),r))
    return out

def ground():
    """Sommerfeld ground. GE -1: ground present, no wire touches it. Every wire must be G["hr"] or more above it."""
    return ["GE -1","EK 0"],"GN 2 0 0 0 %.4g %.4g"%(G["eps"],G["sig"])

def write_deck(title,f,elements,b80=B80):
    """elements: list of (key, wires). Order: feed, element wires, plate spokes and rim, then radials.
    Element heights are measured from the radial plate; every wire is raised by hr when written."""
    ae,li=insulation(); lam=299.792458/f; rim=plate(b80); hub=(0,0,G["gap"]); L=["CM "+title,"CM LD 4 cards (fold-back bends) hold only at the frequency on the FR card","CE"]; n=[0]; LD=[]
    def gw(p0,p1,ns,r):
        p0,p1=[(q[0],q[1],q[2]+G["hr"]) for q in (p0,p1)]
        n[0]+=1; L.append("GW %d %d %.5f %.5f %.5f %.5f %.5f %.5f %.5f"%((n[0],ns)+tuple(p0)+tuple(p1)+(r,)))
    rf,(sx,sy)=G["rfeed"],bu(b80+330); tap=(rf*sx,rf*sy,G["gap"])
    gw((0,0,0),tap,1,RFEED)                  # off centre, the feed leans: the radials must meet in the middle
    for k,ws in elements:
        gap=fgap(k)
        # declare the fold-back to check_continuity
        c=min(range(len(ws)),key=lambda i:abs(ws[i][2]-gap)); t=n[0]+1; m=2 if k=="40" else 4
        near=lambda u,v:min(math.dist(a,b) for a in u[:2] for b in v[:2])<0.0101
        L[1:1]=["CM GAP %d %d %.5f"%(t+i,t+j,gap) for i in range(c-m,c) for j in range(c+1,min(c+m+1,len(ws))) if near(ws[i],ws[j])]
        fo=range(0) if k=="40" else range(c-(1 if CHART[k][1]<0.15 else 3),len(ws))      # the wires of the fold-back
        if fo: _,lp,xb=fold(CHART[k][1],f)
        for i,(p0,p1,d,ms) in enumerate(ws):
            ns=1 if fo and i==c else math.ceil(d/(min(ms,lam/15)*REFINE)-1e-9)
            ns=max(1,min(ns,int(d/(2.001*ae)))); gw(p0,p1,ns,ae)      # never shorter than two radii, NEC-2's limit, even in a refinement check
            LD.append("LD 2 %d 0 0 0.0 %.5E 0.0"%(n[0],lp if i in fo else li))
            if fo and i==c: LD[-1]="LD 4 %d 1 1 0.0 %.5E 0.0"%(n[0],xb)      # valid only at this frequency
    for i in range(NSPOKE):
        if rf and i==11*NSPOKE//12: gw(hub,tap,2,RSPOKE); gw(tap,rim[i],2,RSPOKE)
        else: gw(hub,rim[i],4,RSPOKE)
        gw(rim[i],rim[(i+1)%NSPOKE],2,RSPOKE)
    t=n[0]+1
    for q in radials(f,b80): gw(*q)
    L.insert(1,"CM RADIALS %d %d"%(t,n[0])); ge,gn=ground()          # mesa.py reads this line
    L+=ge+LD+[gn,
        "EX 0 1 1 0 1.0 0.0","FR 0 1 0 0 %.4f 0"%f,
        "RP 0 90 360 1000 0.0 0.0 1.0 1.0","EN"]
    return "\n".join(L)+"\n"

def asbuilt_elements(el,b80=B80):
    return [(k,element(k,el[k],b80)) for k in ["10","12","17","20","40","80"]]

def deck(f,el,b80=B80):
    return write_deck("DXC Signature 9 + 80m inverted L, leg %.1f deg"%b80,f,asbuilt_elements(el,b80),b80)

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
