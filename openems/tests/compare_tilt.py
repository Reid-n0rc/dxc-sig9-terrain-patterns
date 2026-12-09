import _paths
import json,os,numpy as np
for b,x in (('R14',''),('R25',''),('R25','_box'),('R25','_box40'),('R14','_box40')):
    R={t:json.load(open('tilt_%s_%s%s.json'%(b,t,x))) for t in ('p0','p225','p450') if os.path.exists('tilt_%s_%s%s.json'%(b,t,x))}
    if len(R)<2: continue
    for i,f in enumerate(R['p0']['f']):
        g=np.array([r['ring'][i] for r in R.values()]); sp=np.ptp(g,0)   # [el, az]
        print(x+'%s %.1f MHz Z %s | largest change with mesh angle, any direction, at 5/10/20/30/45/60 deg: %s | at 10 deg by direction from downhill (0..315): %s'%(b,f/1e6,' '.join('%.1f%+.1fj'%tuple(r['Z'][i]) for r in R.values()),' '.join('%.2f'%v for v in sp.max(1)),' '.join('%.2f'%v for v in sp[1])))
