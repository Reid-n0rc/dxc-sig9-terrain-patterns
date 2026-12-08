import re, json, numpy as np
from model2 import deck, read_out, BANDS
from provenance import stamp
el=json.load(open("final_el.json")); DECKS={b:deck(f,el) for b,f in BANDS}
bands=["80","40","30","20","17","15","12","10","6"]
GT={}; GV={}; GH={}
for b in bands:
    txt=read_out("dxc"+b,DECKS[b])
    gt=np.full((90,360),-99.); gv=np.full((90,360),-99.); gh=np.full((90,360),-99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+",txt,re.M):
        it=int(round(float(mm.group(1)))); ip=int(round(float(mm.group(2))))
        if 0<=it<90 and 0<=ip<360:
            gv[it,ip]=float(mm.group(3)); gh[it,ip]=float(mm.group(4)); gt[it,ip]=float(mm.group(5))
    GT[b]=gt; GV[b]=gv; GH[b]=gh
    el=90-np.arange(90)
    pk=np.unravel_index(np.argmax(gt),gt.shape)
    # gain at 10 deg elevation: theta=80
    g10=gt[80]; 
    # compass az of max at 10deg
    ipmax=int(np.argmax(g10)); az=(90-ipmax)%360
    print("%3sm peak %5.1f dBi @el%2d | @10deg el: max %5.1f dBi (az %3d), min %5.1f, Vpol max %5.1f, Hpol max %5.1f"%
          (b,gt[pk],90-pk[0],g10.max(),az,g10.min(),GV[b][80].max(),GH[b][80].max()))
np.savez("patterns_final.npz",**{f"{p}{b}":d[b] for p,d in [("t",GT),("v",GV),("h",GH)] for b in bands})
stamp("patterns_final.npz",decks=DECKS)
print("saved patterns_final.npz")
