import json
exec(open("tune_run.py").read().split("results={}")[0])
el = {"10":2.45,"12":2.78,"17":3.83,"20":5.02,"40":11.15,"80":19.5}
for b,f in BANDS:
    txt=run("dxc"+b,deck(f,el)); r,x=getZ(txt)
    print("%3sm  Z(model)=%8.1f%+8.1fj"%(b,r,x))
json.dump(el,open("final_el.json","w"))
