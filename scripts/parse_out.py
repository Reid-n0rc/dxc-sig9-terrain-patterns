import re, numpy as np
bands = ["80","40","30","20","17","15","12","10","6"]
freqs = {"80":3.525,"40":7.025,"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}
G = {}; Z = {}
for b in bands:
    txt = open(r"C:\4nec2\out\dxc%s.out" % b).read()
    m = re.search(r"IMPEDANCE \(OHMS\).*?\n.*?\n\s+1\s+1\s+\S+\s+\S+\s+\S+\s+\S+\s+(\S+)\s*(-?\S+)", txt)
    # robust: find input params line
    m2 = re.search(r"ANTENNA INPUT PARAMETERS.*?\n(?:.*\n){3}\s*1\s+1\s+(.*)", txt)
    vals = m2.group(1).split()
    # columns: Vre Vim Ire Iim Zre Zim ...  (handle fused exponent fields)
    line = m2.group(1)
    nums = re.findall(r"-?\d\.\d+E[+-]\d+", line)
    zre, zim = float(nums[4]), float(nums[5])
    Z[b] = (zre, zim)
    g = np.full((90,360), -99.0)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999.99)\s+(-?\d+\.\d\d|-999.99)\s+(-?\d+\.\d\d|-999.99)\s+", txt, re.M):
        th = float(mm.group(1)); ph = float(mm.group(2)); tot = float(mm.group(5))
        it = int(round(th)); ip = int(round(ph/5.0))
        if 0 <= it < 90 and 0 <= ip < 360: g[it,ip] = tot
    G[b] = g
    el = 90.0 - np.arange(90)           # elevation angle per row
    pk = np.unravel_index(np.argmax(g), g.shape)
    swr = (lambda z: (lambda gam: (1+gam)/(1-gam))(abs((complex(*z)-50)/(complex(*z)+50))))( (zre,zim) )
    print("%3sm  Z=%7.1f%+7.1fj  SWR50=%5.1f  peak %5.1f dBi @ el=%2d az(NEC phi)=%3d" %
          (b, zre, zim, swr, g[pk], 90-pk[0], pk[1]*5))
np.savez(r"patterns_flat.npz", **{("g"+b): G[b] for b in bands})
print("saved patterns_flat.npz")
