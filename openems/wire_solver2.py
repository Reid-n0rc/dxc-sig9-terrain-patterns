"""Second independent thin-wire solver (Galerkin, triangle currents, pulse charges), perfect ground by images.
Run it for the 20 m benchmark: 4.74 m high, 1.04 m touching fold-back, insulated. It must not depend on the spacing
of the pair that stands in for the fold-back."""
import numpy as np, math
c0=299792458.; mu=4e-7*np.pi; e0=1/(mu*c0*c0)
gx,gw=np.polynomial.legendre.leggauss(4); gx=(gx+1)/2; gw=gw/2
def statint(P,A,B,a):
    """integral of 1/R along A-B seen from points P, reduced kernel radius a (analytic)"""
    d=B-A; L=np.linalg.norm(d,axis=-1); u=d/L[...,None]; t=((P-A)*u).sum(-1); rho2=((P-A)**2).sum(-1)-t*t+a*a
    return np.arcsinh((L-t)/np.sqrt(rho2))+np.arcsinh(t/np.sqrt(rho2))
def segint(nodes,rad,k):
    A,B=nodes[:-1],nodes[1:]; n=len(A); L=np.linalg.norm(B-A,axis=1); Q=A[:,None]+(B-A)[:,None]*gx[None,:,None]          # n,4,3
    def mat(SA,SB):
        P=Q[:,:,None,:]; S=np.zeros((n,4,n)); S=statint(P,SA[None,None],SB[None,None],rad[None,None]).astype(complex)
        Qs=SA[:,None]+(SB-SA)[:,None]*gx[None,:,None]; R=np.sqrt(((Q[:,:,None,None,:]-Qs[None,None])**2).sum(-1)+rad[None,None,:,None]**2)
        S+=((np.exp(-1j*k*R)-1)/R*gw).sum(-1)*L[None,None]; return (S*gw[None,:,None]).sum(1)*L[:,None]
    im=np.array([1,1,-1.]); return mat(A,B),mat(A*im,B*im),L
def zin(nodes,rad,f,lser=None):
    """nodes (n+1,3) starting at z=0; rad per segment. Symmetrised with the mean of the two radii's kernels"""
    k=2*np.pi*f*1e6/c0; w=k*c0; S,Si,L=segint(nodes,rad,k); S=(S+S.T)/2; Si=(Si+Si.T)/2; n=len(L); u=np.diff(nodes,axis=0)/L[:,None]
    ui=u*np.array([-1,-1,1.]); D=u@u.T; Di=u@ui.T
    # unknown current at nodes 0..n-1 (node n is the open end). On segment j the current is the mean (constant part) with charge (I_j+1-I_j)/L
    G=np.zeros((n,n)); M=np.zeros((n,n))
    for j in range(n):
        M[j,j]=.5; G[j,j]=-1/L[j]
        if j+1<n: M[j,j+1]=.5; G[j,j+1]=1/L[j]
    Za=1j*w*mu/4/np.pi*(M.T@((D*S+Di*Si)@M)); Zp=1/(1j*w*e0*4*np.pi)*(G.T@((S-Si)@G)); Z=Za+Zp
    if lser is not None: Z=Z+M.T@np.diag(1j*w*lser*L)@M
    v=np.zeros(n,complex); v[0]=1; return 1/np.linalg.solve(Z,v)[0]
def path(H,fb,s,ms,mid=None):
    """straight up H, across s, back down fb"""
    z=lambda a,b,d:np.linspace(a,b,max(1,int(np.ceil(abs(b-a)/d-1e-9)))+1)[1:]
    mid=mid or 3*ms; P=[(0,0,0)]; zb=H-fb
    for a,b,d in((0,zb-.6,.05),(zb-.6,zb-.1,.025),(zb-.1,zb-.03,3*ms),(zb-.03,zb,ms),(zb,zb+.06,ms),(zb+.06,H-.06,mid),(H-.06,H,ms)): P+=[(0,0,q) for q in z(a,b,d)]
    P+=[(s*(i+1)/max(1,round(s/ms)),0,H) for i in range(max(1,round(s/ms)))]
    for a,b,d in((H,H-.06,ms),(H-.06,zb+.06,mid),(zb+.06,zb,ms)): P+=[(s,0,q) for q in z(a,b,d)]
    return np.array(P,float)
def res(fn,lo,hi):
    for _ in range(12):
        f=(lo+hi)/2
        if fn(f).imag<0: lo=f
        else: hi=f
    return lo
H,fb=4.74,1.04
ae,li=.55e-3*math.exp((1-1/3.5)*math.log(1.22/.55)),2e-7*(1-1/3.5)*math.log(1.22/.55)
C,Lt,Rc,Rl=42.7e-12,.5738e-6,1.664e-3,1.188e-3
def par(s,f,fb=fb):
    w=2e6*np.pi*f; r=Rc*Rc/s; l=4e-7*math.log(Rc/Rl); u=math.log(s/r); Ln,Cn=4e-7*u+2*l,np.pi*e0/u; Zn=math.sqrt(Ln/Cn); Xt=math.sqrt(Lt/C)*math.tan(w*math.sqrt(Lt*C)*fb)
    return r,l,Zn*math.tan(math.atan(Xt/Zn)-w*math.sqrt(Ln*Cn)*fb)-w*2e-7*s*(math.log(2*s/r)-1)
def mine(s,f,H=H,fb=fb,ms=None,dx=0):
    P=path(H,fb,s,ms or min(s,.004)); r,l,xb=par(s,f,fb); xb+=dx; m=(P[:-1]+P[1:])/2; L=np.linalg.norm(np.diff(P,axis=0),axis=1); F=m[:,2]>H-fb; b=abs(np.diff(P,axis=0)[:,0])>1e-9
    rad=np.where(F,r,ae); ls=np.where(F,l,li); ls[b]=xb/(2e6*np.pi*f)/L[b].sum(); return zin(P,rad,f,ls)
if __name__=='__main__':
    for s in (Rc*Rc/ae,.004,.006,.010): print('stand-in spacing %.2f mm: resonance %.3f MHz'%(1e3*s,res(lambda f:mine(s,f),13,16)),flush=True)
