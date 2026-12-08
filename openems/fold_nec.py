"""NEC-2: resonance of each element alone over perfect ground, with its touching fold-back divided by without (model2.fold)."""
import paths
import math, re, model2 as m, pynec_engine as pe
EL={k:v[0] for k,v in m.CHART.items()}; T={'20':.9797,'30':.9890,'17':.9973,'12':.9963,'10':.9958}
def bis(fn,lo,hi):
    for _ in range(13):
        f=(lo+hi)/2
        if fn(f).imag<0: lo=f
        else: hi=f
    return lo
ae,li=m.insulation()
def z(k,f,fold,ref=1.):
    """straight vertical wire from perfect ground, cut length EL; with or without its touching fold"""
    L,fb=EL[k],m.CHART[k][1]; H=L-fb; s,l,x=m.fold(fb,f); G=[(0,0,0,H-fb-.35,.05),(0,H-fb-.35,0,H-fb-.1,.02),(0,H-fb-.1,0,H-fb-.03,3*s),(0,H-fb-.03,0,H-fb,s)]
    n=lambda d,ms:max(1,math.ceil(d/ms/ref-1e-9)); W=[]; D=[]
    def gw(x0,z0,x1,z1,ms,ld):
        d=math.dist((x0,z0),(x1,z1)); t=len(W)+1; W.append('GW %d %d %.5f 0 %.5f %.5f 0 %.5f %.5f'%(t,n(d,ms),x0,z0,x1,z1,ae)); D.append(ld%t)
    LI='LD 2 %%d 0 0 0 %.5E 0'%li; LF='LD 2 %%d 0 0 0 %.5E 0'%l
    gw(0,0,0,H-fb-.35,.05,LI); gw(0,H-fb-.35,0,H-fb-.1,.02,LI); gw(0,H-fb-.1,0,H-fb-.03,3*s,LI); gw(0,H-fb-.03,0,H-fb,s,LI)
    if fold: gw(0,H-fb,0,H,s,LF); t=len(W)+1; W.append('GW %d 1 0 0 %.5f %.5f 0 %.5f %.5f'%(t,H,s,H,ae)); D.append('LD 4 %d 1 1 0 %.5E 0'%(t,x)); gw(s,H,s,H-fb,s,LF)
    else: gw(0,H-fb,0,H,s,LI)
    return pe.feed_z('\n'.join(['CE']+W+['GE 1','EK 0']+D+['GN 1','EX 0 1 1 0 1 0','FR 0 1 0 0 %.6f 0'%f,'EN'])+'\n')
for k in T:
    f0=75/(EL[k]-m.CHART[k][1]); a=bis(lambda f:z(k,f,1),f0*.85,f0*1.02); b=bis(lambda f:z(k,f,0),f0*.85,f0*1.02); h=bis(lambda f:z(k,f,1,.5),f0*.85,f0*1.02)
    print('%s m: folded %.3f (halved %.3f), no fold %.3f, ratio %.4f, independent %.4f, difference %+.2f%%'%(k,a,h,b,a/b,T[k],100*(a/b/T[k]-1)),flush=True)
