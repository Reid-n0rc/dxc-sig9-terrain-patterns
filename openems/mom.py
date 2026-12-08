"""Independent check: own thin-wire solver (mixed potential, pulse currents), vertical wires over perfect ground, bare wire.
Compares an explicit folded end with one fat wire + series stub reactance."""
import numpy as np, math
MU0,EPS0,C0=4e-7*np.pi,8.8541878e-12,299792458.
xg,wg=np.polynomial.legendre.leggauss(16)
def G(p,q0,q1,a,k):
    """integral of exp(-jkR)/(4 pi R) over straight element q0->q1, observed at p; static part exact"""
    d=q1-q0; L=np.linalg.norm(d,axis=-1); u=d/L[...,None]; r=p-q0; s=(r*u).sum(-1); rho=np.sqrt(np.maximum((r*r).sum(-1)-s*s,0)+a*a)
    st=np.arcsinh((L-s)/rho)+np.arcsinh(s/rho); o=0
    for x,w in zip(xg,wg): t=(x+1)/2*L; R=np.sqrt(rho**2+(t-s)**2); o=o+w/2*L*(np.exp(-1j*k*R)-1)/R
    return (st+o)/(4*np.pi)
def solve(path,rad,f,loads={},radm=None):
    """path: nodes along one continuous wire from ground to its free end. rad: radius per element for charge (radm: for current, if insulated). loads: {node: ohms}"""
    P=np.array(path); w=2*np.pi*f; k=w/C0; n=len(P)-1; mid=(P[1:]+P[:-1])/2; l=np.linalg.norm(np.diff(P,axis=0),axis=1); im=np.array([1,1,-1.])
    # current unknowns at nodes 0..n-1 (zero at the free end), each spanning half the neighbouring elements; charge on elements
    lo=np.vstack([P[:1],mid[:-1]]); hi=mid[:n]; rm=rad if radm is None else radm; rn=np.array([rm[0]]+[math.sqrt(rm[i-1]*rm[i]) for i in range(1,n)])
    Z=np.zeros((n,n),complex); pc=P[:n]; dv=hi-lo
    for a0,a1,sg in ((lo,P[:n],1),(P[:n],hi,1),(lo*im,P[:n]*im,-1),(P[:n]*im,hi*im,-1)):
        ok=np.linalg.norm(a1-a0,axis=1)>1e-9; d=(a1-a0)[ok]; g=G(pc[:,None],a0[ok][None],a1[ok][None],rn[ok][None] if sg==1 else 0*rn[ok][None]+rn[ok][None],k)
        Z[:,ok]+=1j*w*MU0*g*sg*(dv@(d/np.linalg.norm(d,axis=1)[:,None]).T)
    phi=(G(mid[:,None],P[:-1][None],P[1:][None],np.array(rad)[None],k)-G(mid[:,None],P[:-1][None]*im,P[1:][None]*im,np.array(rad)[None],k))/(1j*w*EPS0*l)
    D=np.zeros((n,n)); D[range(n),range(n)]=1; D[range(n-1),range(1,n)]=-1            # charge of element i = I_i - I_{i+1}
    V=phi@D; Z[0]+=V[0]; Z[1:]+=V[1:]-V[:-1]
    for i,x in loads.items(): Z[i,i]+=x
    b=np.zeros(n,complex); b[0]=1; I=np.linalg.solve(Z,b); return 1/I[0],I
def line(p,q,ds): n=max(1,round(math.dist(p,q)/ds)); return [np.array(p)+(np.array(q)-np.array(p))*i/n for i in range(1,n+1)]
def grade(T,fine,top): return [(0,0,0)]+line((0,0,0),(0,0,T-.2),.02)+line((0,0,T-.2),(0,0,T),top)
def res(fn,f0):
    f=np.linspace(.94,1.05,9)*f0; z=np.array([fn(q)[0] for q in f]); i=[i for i in range(8) if z[i].imag<0<=z[i+1].imag]; return [round(float(f[j]-z[j].imag*(f[1]-f[0])/(z[j+1].imag-z[j].imag))/1e6,3) for j in i]
if __name__=="__main__":
    a=.00097
    for nm,H,fb,f0 in (('20 m',4.75,1.04,14.6e6),('10 m',2.45,.06,28.6e6)):
        for ds in (.006,.004):
            single=grade(H,.02,.01); print(nm,'ds %.0f mm'%(1e3*ds),'no fold',res(lambda f:solve(single,[a]*(len(single)-1),f),f0),end=' ')
            for s in (.006,.012):
                b=[(0,0,0)]+line((0,0,0),(0,0,H-fb-.3),.02)+line((0,0,H-fb-.3),(0,0,H-fb),ds); j=len(b)-1
                two=b+line((0,0,H-fb),(0,0,H),ds)+line((0,0,H),(s,0,H),ds)+line((s,0,H),(s,0,H-fb+s),ds); rc=math.sqrt(a*s); one=b+line((0,0,H-fb),(0,0,H),ds)
                X=lambda f:1j*120*math.acosh(s/2/a)*math.tan(2*np.pi*f/C0*(fb-s/2))/4
                print('| %g mm: two wires'%(1e3*s),res(lambda f:solve(two,[a]*(len(two)-1),f),f0),'fat wire + stub',res(lambda f:solve(one,[a]*j+[rc]*(len(one)-1-j),f,{j:X(f)}),f0),end=' ',flush=True)
            print()
