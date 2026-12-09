import _paths
import json,os,numpy as np
for b in ('R14','R25'):
    R={t:json.load(open('rot_%s_%s.json'%(b,t))) for t in ('t0','t14','t28') if os.path.exists('rot_%s_%s.json'%(b,t))}
    if len(R)<2: continue
    for i,f in enumerate(R['t0']['f']):
        m=np.array([np.mean(r['ring'][i],1) for r in R.values()]); a=np.array([np.ptp(r['ring'][i],1) for r in R.values()])
        print('%s %.1f MHz Z %s | spread of azimuth-mean gain between positions at 5/10/20/30/45/60/75: %s | largest swing round the azimuth: %s'%(b,f/1e6,' '.join('%.1f%+.1fj'%tuple(r['Z'][i]) for r in R.values()),' '.join('%.2f'%v for v in np.ptp(m,0)),' '.join('%.2f'%v for v in a.max(0))))
