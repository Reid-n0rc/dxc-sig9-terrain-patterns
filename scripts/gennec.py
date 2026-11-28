import math, os

OUT = r"C:\4nec2\out"
# compass bearing -> unit vector (x=E, y=N)
def bu(b): r=math.radians(b); return (math.sin(r), math.cos(r))

PLATE = 0.35          # driven plate height
RW = 0.0005           # element wire radius (m)
B80 = 323.0           # bearing of 80m horizontal leg

# bands: name, CW freq MHz
BANDS = [("80",3.525),("40",7.025),("30",10.110),("20",14.025),
         ("17",18.080),("15",21.025),("12",24.895),("10",28.025),("6",50.095)]

def segs(L, f, per=15, mn=1, mx=60):
    lam = 299.792458/f
    return max(mn, min(mx, int(math.ceil(L/(lam/per)))))

def deck(f):
    lines = []
    W=[]  # (x1,y1,z1,x2,y2,z2,len)
    hub=(0,0,PLATE)
    # source wire: ground to plate
    W.append((0,0,0, 0,0,PLATE, PLATE))
    # vertical elements: (length, offset bearing)
    for L,ob in [(2.45,0),(2.78,90),(4.82,270),(3.83,180)]:  # 10,12,20,17
        ux,uy=bu(ob)
        W.append((0,0,PLATE, 0.2*ux,0.2*uy,PLATE+L, L))
    # 40m: 8.65 up at bearing 45 offset, fold back down 2.50 offset outward
    ux,uy=bu(45)
    top=(0.2*ux,0.2*uy,PLATE+8.65)
    W.append((0,0,PLATE, top[0],top[1],top[2], 8.65))
    fb=2.50; dz=math.sqrt(fb*fb-0.15*0.15)
    W.append((top[0],top[1],top[2], top[0]+0.15*ux,top[1]+0.15*uy,top[2]-dz, fb))
    # 80m inv-L: vertical 4.65 to z=5.0 leaning toward 323, then 14.85 horizontal
    ux,uy=bu(B80)
    bend=(0.3*ux,0.3*uy,5.0)
    W.append((0,0,PLATE, bend[0],bend[1],bend[2], 5.0-PLATE))
    W.append((bend[0],bend[1],bend[2], bend[0]+14.85*ux,bend[1]+14.85*uy,5.0, 14.85))
    lines.append("CM DX Commander Signature 9 + 80m inv-L @ %.3f MHz" % f)
    lines.append("CM 64x10m radial screen, avg ground er=13 sigma=8mS/m")
    lines.append("CE")
    for i,(x1,y1,z1,x2,y2,z2,L) in enumerate(W,1):
        ns = 1 if i==1 else segs(L,f)
        lines.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f" %
                     (i,ns,x1,y1,z1,x2,y2,z2, 0.005 if i==1 else RW))
    lines.append("GE 1")
    lines.append("EK 0")
    lines.append("GN 0 64 0 0 13.0 0.008 10.0 0.0005")
    lines.append("EX 0 1 1 0 1.0 0.0")
    lines.append("FR 0 1 0 0 %.4f 0" % f)
    lines.append("RP 0 90 360 1000 0.0 0.0 1.0 1.0")
    lines.append("EN")
    return "\n".join(lines)+"\n"

for name,f in BANDS:
    p = os.path.join(OUT, "dxc%s.inp" % name)
    open(p,"w").write(deck(f))
    print("wrote", p)
