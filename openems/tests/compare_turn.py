"""Turning test: gain at 10 deg when the same antenna is turned on the mesh. Limit set beforehand: 0.3 dB. Usage: compare_turn.py [suffix of a corrected set]"""
import _paths
import json,os,sys,numpy as np
x=sys.argv[1] if len(sys.argv)>1 else ''; N=json.load(open('turn_nec.json')); get=lambda n: json.load(open('ref_%s.json'%n)) if os.path.exists('ref_%s.json'%n) else None
for b in ('S4','D4','S4f'):
    R={a:get('%s%s_a%d'%(b,x,a)) for a in (0,225,450)}
    if not R[0]: continue
    for i,f in enumerate(R[0]['f']):
        o=[]
        for a in (225,450):
            if R[a]: o.append('%4.1f deg: along %+.2f between %+.2f (Z %.0f%+.0fj)'%(a/10,*[R[a]['gain_along_between'][i][q][1]-R[0]['gain_along_between'][i][q][1] for q in (0,1)],*R[a]['Z'][i]))
        n=[n for n in N if n['case']==b and b=='D4' and abs(n['f']-f/1e6)<1e-6]; t='' if not n else ' | minus NEC (Z %.0f%+.0fj): '%tuple(n[0]['Z'])+'; '.join('%.1f deg %+.2f %+.2f'%(a/10,*[R[a]['gain_along_between'][i][q][1]-n[0]['gain'][q][1] for q in (0,1)]) for a in R if R[a])
        print('%-4s %.1f MHz Z at 0 deg %.0f%+.0fj | change from 0 deg: %s%s'%(b,f/1e6,*R[0]['Z'][i],'; '.join(o),t))
c=get('S4_a0'); 
if os.path.exists('cyl_S4_n256.json'):
    q=json.load(open('cyl_S4_n256.json'))
    for i,f in enumerate(q['f']): print('S4 %.1f MHz cylindrical (no steps) Z %.1f%+.1fj; Cartesian at 0 deg (no steps) minus it: along %+.2f between %+.2f'%(f/1e6,*q['Z'][i],*[c['gain_along_between'][i][k][1]-q['gain'][i][k][1] for k in (0,1)]))
