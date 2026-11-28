import numpy as np, re, json
from model2 import *
el=json.load(open("final_el.json"))

def parse_grid(txt):
    g=np.full((90,72),-99.); gh=np.full((90,72),-99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+",txt,re.M):
        it=int(round(float(mm.group(1)))); ip=int(round(float(mm.group(2))/5))
        if 0<=it<90 and 0<=ip<72:
            g[it,ip]=float(mm.group(5)); gh[it,ip]=float(mm.group(4))
    return g,gh

# leg-south variant (bearing 180), as-built lengths
out={}
for b,f in [("30",10.110),("20",14.025),("17",18.080),("15",21.025),("12",24.895),("10",28.025)]:
    txt=run("jas"+b, deck(f,el,b80=180.0))
    g,gh=parse_grid(txt); out[b]=g
np.savez("legsouth.npz", **{b:out[b] for b in out})
# convert to compass + terrain-correct at az 325 and 40
T=np.load("terrain_profiles.npz"); AZT=T["az"]; hor=T["hor"]; dhor=T["dhor"]
prof=T["prof"]; R=T["r"]; z0=float(T["z0"])
m=R<=500
slope=np.degrees(np.arctan((prof[:,m]-z0)@R[m]/(R[m]@R[m])))
shift=np.clip(-slope,0,3.0)
els=np.arange(90)
def tocomp(g):
    o=np.full((90,72),-99.)
    for it in range(90):
        elv=90-it
        if elv>89: elv=89
        for ip in range(72): o[elv,(90-5*ip)%360//5]=g[it,ip]
    return o
def corr_at(gc, azdeg, fMHz):
    lam=299.792458/fMHz; ia=azdeg//5
    k=int(np.argmin(np.abs(((AZT-azdeg)+180)%360-180)))
    gt=np.interp(np.clip(els+shift[k],0,89),els,gc[:,ia])
    nu=np.radians(hor[k]-els)*np.sqrt(2*dhor[k]/lam)
    L=np.zeros_like(nu); mm2=nu>-0.78
    L[mm2]=6.9+20*np.log10(np.sqrt((nu[mm2]-0.1)**2+1)+nu[mm2]-0.1)
    return gt-np.clip(L,0,25)
F={"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}
# no-L grids from existing out files
res={}
for b in ["30","20","17","15","12","10"]:
    gn,_=parse_grid(open(r"C:\4nec2\out\nol%s.out"%b).read())
    gs=out[b]
    C=np.load("corrected.npz")
    for tag,grid in [("asbuilt",None),("noL",tocomp(gn)),("legS",tocomp(gs))]:
        if tag=="asbuilt":
            g325=C[b+"_corr"][:,325//5]; g40=C[b+"_corr"][:,40//5]
        else:
            g325=corr_at(grid,325,F[b]); g40=corr_at(grid,40,F[b])
        res.setdefault(b,{})[tag]=dict(ja5=float(g325[5]),ja10=float(g325[10]),eu5=float(g40[5]),eu10=float(g40[10]))
json.dump(res,open("ja_variants.json","w"),indent=1)
for b in res:
    r=res[b]
    print("%3sm  JA@5: asbuilt %6.1f  noL %6.1f  legS %6.1f | EU@5: %6.1f %6.1f %6.1f"%(
        b,r["asbuilt"]["ja5"],r["noL"]["ja5"],r["legS"]["ja5"],
        r["asbuilt"]["eu5"],r["noL"]["eu5"],r["legS"]["eu5"]))
