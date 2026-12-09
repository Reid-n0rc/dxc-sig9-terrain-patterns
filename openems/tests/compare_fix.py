"""Corrected stepped radials against the step-free case S4_a0 (and D4 against NEC). 10 deg elevation, along / between radials."""
import _paths
import json,os,numpy as np
N=json.load(open('turn_nec.json')); get=lambda n: json.load(open('ref_%s.json'%n)) if os.path.exists('ref_%s.json'%n) else None; T=get('S4_a0')
for i,f in enumerate(T['f']):
    o=[]
    for n in ('S4_a225','S4c_a225','S4_a450','S4c_a450','S4c_a0'):
        r=get(n)
        if r: o.append('%s %+.2f %+.2f (Z %.0f%+.0fj)'%(n,*[r['gain_along_between'][i][q][1]-T['gain_along_between'][i][q][1] for q in (0,1)],*r['Z'][i]))
    print('S4 %.1f MHz, minus step-free (Z %.0f%+.0fj): '%(f/1e6,*T['Z'][i])+'; '.join(o))
for i,f in enumerate(T['f']):
    n=[n for n in N if n['case']=='D4' and abs(n['f']-f/1e6)<1e-6][0]; o=[]
    for c in ('D4_a0','D4c_a0','D4_a225','D4c_a225','D4_a450','D4c_a450'):
        r=get(c)
        if r: o.append('%s %+.2f %+.2f (Z %.0f%+.0fj)'%(c,*[r['gain_along_between'][i][q][1]-n['gain'][q][1] for q in (0,1)],*r['Z'][i]))
    print('D4 %.1f MHz, minus NEC (Z %.0f%+.0fj): '%(f/1e6,*n['Z'])+'; '.join(o))
