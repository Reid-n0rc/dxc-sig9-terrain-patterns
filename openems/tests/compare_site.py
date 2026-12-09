import _paths
import json,os,numpy as np
import sys
x=sys.argv[1] if len(sys.argv)>1 else ''
for b in ('R50','R25','R18','R14','R7','R3'):
    R={t:json.load(open('site_%s_%s%s.json'%(b,t,x))) for t in ('s0','s225','s450') if os.path.exists('site_%s_%s%s.json'%(b,t,x))}
    if len(R)<2: continue
    for i,f in enumerate(R['s0']['f']):
        g=np.array([r['ring'][i] for r in R.values()]); sp=np.ptp(g,0)
        print('%s %.1f MHz (%d positions) Z %s | largest change with mesh angle at 5/10/20/30/45/60 deg: %s | at 10 deg by direction from the leg (0..315): %s | unsettled %.3f'%(b,f/1e6,len(R),' '.join('%.1f%+.1fj'%tuple(r['Z'][i]) for r in R.values()),' '.join('%.2f'%v for v in sp.max(1)),' '.join('%.2f'%v for v in sp[1]),max(abs(r['tail'][i]) for r in R.values())))
