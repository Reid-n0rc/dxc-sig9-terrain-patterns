"""NEC-2, Sommerfeld ground (GN 2), explicit radials, on the antennas of ref_oems.py -> ref_nec.json
Bare wire 0.8 mm, fed in its lowest 50 mm, height H to the top. No plates (openEMS has about 30 mm ones at the feed gap).
E4: base and 4 radials 1 m above soil. R7/R14/R25: 64 radials of 10 m at 10, 20 and 50 mm. 'fine' halves the segments."""
import _paths
import json, math, numpy as np, PyNEC
from concurrent.futures import ProcessPoolExecutor
EL=(5,10,20,30,45,60,75); F={'R7':(10.1,7.025),'R14':(5.05,14.025),'R25':(2.83,24.895),'E4':(2.83,24.895)}
def job(a):
    c0,s,h,ra,fine=a; H,f0=F[c0]; f=f0*s; nr,L=(4,3.) if c0=='E4' else (64,10.); k=2 if fine else 1
    c=PyNEC.nec_context(); g=c.get_geometry(); w=.0008
    g.wire(1,1,0,0,h,0,0,h+.05,w,1,1); g.wire(2,5*k,0,0,h+.05,0,0,h+.3,w,1,1); g.wire(3,k*math.ceil((H-.3)/.1),0,0,h+.3,0,0,h+H,w,1,1)
    for i in range(nr):
        t=2*math.pi*i/nr; x,y=math.sin(t),math.cos(t)
        for j,(r0,r1,n) in enumerate(((0,.2,4),(.2,.8,5),(.8,L,math.ceil((L-.8)/.35)))): g.wire(10+3*i+j,n*k if j else n,r0*x,r0*y,h,r1*x,r1*y,h,ra,1,1)
    c.geometry_complete(0); c.gn_card(2,0,13.,.008,0,0,0,0); c.ex_card(0,1,1,0,1.,0,0,0,0,0); c.fr_card(0,1,f,0); c.rp_card(0,90,1,1,0,0,0,0,90.,1,1,0,0)
    G=np.ravel(c.get_radiation_pattern(0).get_gain_tot()); z=complex(np.ravel(c.get_input_parameters(0).get_impedance())[0]); assert len(G)==90 and G[0]<-40 and -12<G[80]<5, ('pattern angles look wrong',G[:3],G[80])
    return a,[z.real,z.imag],[float(G[90-e]) for e in EL]
if __name__=='__main__':
    J=[('E4',s,1.,r,fi) for r,fi in ((.0005,0),(.0005,1),(.005,0)) for s in (.85,1.,1.15)]+[(b,s,h,.0005,0) for b in ('R25','R14','R7') for h in (.01,.02,.05) for s in (.85,1.,1.15)]; O=[]
    with ProcessPoolExecutor(3) as p:
        for a,z,G in p.map(job,J): O.append(dict(case=a[0],scale=a[1],h=a[2],ra=a[3],fine=a[4],Z=z,gain=G)); print('NEC %-4s x%.2f h %4.0f mm radial %.1f mm%s Z %.1f%+.1fj %s'%(a[0],a[1],1e3*a[2],1e3*a[3],' fine' if a[4] else '',*z,np.round(G,2)),flush=True)
    json.dump(dict(el=EL,r=O),open('ref_nec.json','w')); print('NEC reference done')
