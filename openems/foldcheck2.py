"""Final fold treatment in openEMS against the thin-wire reference (mom.py): short loops as a thicker end, long folds as a 6 mm pair."""
import paths, math, openems_geo as g, model2 as m
from openems_model import build; from pair2d import pair
A,B,ER=m.G['a'],m.G['b'],m.G['er']; P=pair(A,B,.00244,ER,480)
def cross(f,z): return [(round(float(f[i]-z[i].imag*(f[i+1]-f[i])/(z[i+1].imag-z[i].imag)),3),round(float(z[i].real),1)) for i in range(len(f)-1) if z[i].imag<0<=z[i+1].imag]
def go(nm,k,w,f0,plate=None,**kw):
    M=build('runs/fc2',{k:w},[f0*.85e6,f0*1.15e6],False,gap=g.GAP,plate=plate or g.r3(g.R),rw=A,ae=g.AE,Rb=12.5,zbot=-8.,ztop=12.,dfar=.6,end=1e-4,**kw); f,z=M['sweep']; c=cross(f/1e6,z); print('FC2 %-34s'%nm,c,'%.0f s'%M['seconds'],flush=True); return c[0][0]
for k,L,f0 in (('10',2.50,28.),('12',2.83,24.8),('17',3.86,18.2)):
    x,y=g.xy(k); T=g.r3(g.GAP+L-.06); w=[(x,y,g.GAP),(x,y,g.r3(T-.06)),(x,y,T)]; a=go(k+' m no loop',k,w,f0); b=go(k+' m loop as thicker end',k,w,f0,loops={k:(.06,P)}); print('RATIO %s %.4f'%(k,b/a),flush=True)
x,y=g.xy('30'); T=g.r3(g.GAP+7.47-.78); a=go('30 m no fold','30',[(x,y,g.GAP),(x,y,T)],10.4); b=go('30 m fold','30',[(x,y,g.GAP),(x,y,T),(x,g.r3(y-.006),T),(x,g.r3(y-.006),g.r3(T-.78))],10.4,pairs={'30':P}); print('RATIO 30 %.4f'%(b/a),flush=True)
w=[(0.,0.,g.GAP),(0.,0.,4.74)]; a=go('benchmark no fold','b',w,14.6,plate=.03,sig=1e6); b=go('benchmark fold','b',w+[(.006,0.,4.74),(.006,0.,3.70)],14.6,plate=.03,sig=1e6,pairs={'b':P}); print('RATIO benchmark %.4f (mom.py 0.9795)'%(b/a),flush=True)
