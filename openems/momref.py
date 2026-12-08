"""Reference for the real insulated wire: resonance with the touching fold divided by resonance without it."""
import paths, math, numpy as np, json
from mom import *
from pair2d import pair
a,b,er=.00055,.00122,3.5; ae=a*(b/a)**(1-1/er); out={}
for k,H,fb,f0 in (('20',4.791,1.04,14.5e6),('30',6.741,.78,10.2e6),('17',3.851,.06,18.1e6),('12',2.821,.06,24.6e6),('10',2.491,.06,27.9e6)):
    for D in (.00244,.006):
        P=pair(a,b,D,er,480)
        for ds in (.01,.006):
            B=[(0,0,0)]+line((0,0,0),(0,0,H-fb-.3),.02)+line((0,0,H-fb-.3),(0,0,H-fb),ds); j=len(B)-1; one=B+line((0,0,H-fb),(0,0,H),ds); n=len(one)-1
            X=lambda f:1j*P['Z0']*math.tan(2*np.pi*f/C0/P['vf']*(fb-D/2))/4
            f1=res(lambda f:solve(one,[ae]*n,f,{},[a]*n),f0)[0]; f2=res(lambda f:solve(one,[ae]*j+[P['rc']]*(n-j),f,{j:X(f)},[a]*j+[P['rm']]*(n-j)),f0)[0]
            f3=res(lambda f:solve(one,[ae]*j+[P['rc']]*(n-j),f,{},[a]*j+[P['rm']]*(n-j)),f0)[0]
            print('%s m  D %.2f mm  ds %2.0f mm: no fold %.3f, fold %.3f, ratio %.4f | without the stub reactance %.4f'%(k,1e3*D,1e3*ds,f1,f2,f2/f1,f3/f1),flush=True); out['%s_%g'%(k,1e3*D)]=f2/f1
P=pair(a,b,.00244,er,480); H,fb=4.74,1.04; B=[(0,0,0)]+line((0,0,0),(0,0,H-fb-.3),.02)+line((0,0,H-fb-.3),(0,0,H-fb),.006); j=len(B)-1; one=B+line((0,0,H-fb),(0,0,H),.006); n=len(one)-1
X=lambda f:1j*P['Z0']*math.tan(2*np.pi*f/C0/P['vf']*(fb-.00122))/4
f1=res(lambda f:solve(one,[ae]*n,f,{},[a]*n),14.6e6)[0]; f2=res(lambda f:solve(one,[ae]*j+[P['rc']]*(n-j),f,{j:X(f)},[a]*j+[P['rm']]*(n-j)),14.6e6)[0]
print('20 m benchmark (used in gate.py): no fold %.3f, fold %.3f, ratio %.4f'%(f1,f2,f2/f1),flush=True)
json.dump(out,open('fold_reference.json','w'),indent=1)
