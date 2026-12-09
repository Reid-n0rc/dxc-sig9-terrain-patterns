"""openEMS against NEC (GN 2, radials 20 mm up) on the reference antennas. NEC's own spread for 10 to 50 mm is printed beside it."""
import _paths
import json,glob,numpy as np
N=json.load(open('ref_nec.json'))['r']; print('case        freq  cell |  Z openEMS / NEC                | openEMS - NEC (dB) at 5/10/20/30/45/60/75        | NEC spread with height at 10/60 | unsettled')
for p in sorted(glob.glob('ref_[ER]*.json')):
    c=p[4:-5]; b=c.split('_')[0]; o=json.load(open(p))
    for i,s in enumerate((.85,1.,1.15)):
        q=[r for r in N if r['case']==b and r['scale']==s and r['ra']==.0005 and not r['fine']]; n=[r for r in q if r['h'] in (1.,.02)][0]; sp=np.ptp([r['gain'] for r in q],0)
        print('%-10s x%.2f %.2f | %6.1f%+7.1fj / %6.1f%+7.1fj | %s | %.2f %.2f | %.3f'%(c,s,o['radial_cell'],*o['Z'][i],*n['Z'],' '.join('%+.2f'%v for v in np.array(o['gain'][i])-n['gain']),sp[1],sp[5],o['tail'][i]))
