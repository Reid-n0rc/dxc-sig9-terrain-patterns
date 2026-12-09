"""NEC GN 2 for ref_turn.py -> turn_nec.json"""
import _paths
import json, math, numpy as np, PyNEC
EL=(5,10,20,30,45,60,75); O=[]
for c,h,drop in (('S4',.01,0.),('S4',.02,0.),('S4',.05,0.),('D4',5.,3.7)):
    for f in (14.025,21.025,24.895,28.025):
        H=math.sqrt(100-drop**2)/10; V=-drop/10; n=PyNEC.nec_context(); g=n.get_geometry(); g.wire(1,1,0,0,h,0,0,h+.05,.0008,1,1); g.wire(2,5,0,0,h+.05,0,0,h+.3,.0008,1,1); g.wire(3,26,0,0,h+.3,0,0,h+2.83,.0008,1,1)
        for i in range(4):
            x,y=((0,1),(1,0),(0,-1),(-1,0))[i]
            for j,(a,b,k) in enumerate(((0,.2,4),(.2,.8,5),(.8,10.,40))): g.wire(10+3*i+j,k,a*H*x,a*H*y,h+a*V,b*H*x,b*H*y,h+b*V,.0005,1,1)
        n.geometry_complete(0); n.gn_card(2,0,13.,.008,0,0,0,0); n.ex_card(0,1,1,0,1.,0,0,0,0,0); n.fr_card(0,1,f,0); n.rp_card(0,90,2,1,0,0,0,0,0,1,45,0,0)
        G=np.array(n.get_radiation_pattern(0).get_gain_tot()).reshape((90,2),order='F'); assert G[0].max()<-30 and G[80].max()<5 and G[80].min()>-15,(G[0],G[80]); z=complex(np.ravel(n.get_input_parameters(0).get_impedance())[0])
        O.append(dict(case=c,h=h,f=f,Z=[z.real,z.imag],gain=[[float(G[90-e,q]) for e in EL] for q in (0,1)])); print('NEC %s h %.2f %.2f MHz Z %.1f%+.1fj along %s between %s'%(c,h,f,z.real,z.imag,*[np.round(O[-1]['gain'][q],2) for q in (0,1)]),flush=True)
json.dump(O,open('turn_nec.json','w'))
