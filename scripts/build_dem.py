import laspy, numpy as np, glob
SX, SY = 340630.2, 4319903.7
files = [f for f in glob.glob(r"C:\Users\kc0id\Downloads\*.laz")]
res = 2.0
pts_all = []
for f in files:
    try:
        las = laspy.read(f)
    except Exception as e:
        print("skip", f.split("\\")[-1], e); continue
    cls = las.classification
    g = np.isin(cls, [2])         # ground
    x = np.asarray(las.x[g]); y = np.asarray(las.y[g]); z = np.asarray(las.z[g])
    print(f.split("\\")[-1], "ground pts:", g.sum(), "of", len(cls))
    pts_all.append(np.column_stack([x,y,z]))
P = np.vstack(pts_all)
print("total ground pts:", len(P))
x0,x1 = P[:,0].min(), P[:,0].max(); y0,y1 = P[:,1].min(), P[:,1].max()
nx = int((x1-x0)/res)+1; ny = int((y1-y0)/res)+1
print("grid %dx%d  extent x %.0f-%.0f y %.0f-%.0f" % (nx,ny,x0,x1,y0,y1))
ix = ((P[:,0]-x0)/res).astype(int); iy = ((P[:,1]-y0)/res).astype(int)
flat = iy*nx+ix
sz = np.zeros(nx*ny); ct = np.zeros(nx*ny)
np.add.at(sz, flat, P[:,2]); np.add.at(ct, flat, 1)
dem = np.full(nx*ny, np.nan); m = ct>0; dem[m] = sz[m]/ct[m]
dem = dem.reshape(ny,nx)
print("coverage: %.1f%% cells" % (100*m.mean()))
# site elevation: nearest filled cells around site
jx = int((SX-x0)/res); jy = int((SY-y0)/res)
win = dem[max(0,jy-5):jy+6, max(0,jx-5):jx+6]
print("site cell z:", dem[jy,jx], " 11x11 med:", np.nanmedian(win))
np.savez_compressed("lidar_dem.npz", dem=dem.astype(np.float32), x0=x0, y0=y0, res=res)
