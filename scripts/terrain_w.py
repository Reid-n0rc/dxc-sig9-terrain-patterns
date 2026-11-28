"""Reflection-zone-tracking splice weights.

For each (azimuth, elevation): the ground that forms the ray's reflection lies
near d = h_eff / tan(el). Weight for the mesa (valley) model = measured drop of
that zone below the site / 8 m, clipped 0..1; weight for the southern-rise
model = measured rise / 5.5 m. Smooth in azimuth (profiles 3-bin smoothed) and
smooth in elevation by construction. No arbitrary arcs or tapers remain."""
import numpy as np

_T = np.load("terrain_profiles.npz")
_R = _T["r"].astype(float)
_PROF = _T["prof"]
_Z0 = float(_T["z0"])
_ELS = np.arange(90)

NAZ = 360
def _profile_at(ia):
    """terrain profile for 1-deg azimuth bin ia, linearly interpolated between
    the 5-deg LiDAR/DEM profiles (they are smooth and already 3-bin smoothed)."""
    f = (ia % 360) / 5.0
    i0 = int(np.floor(f)) % 72; i1 = (i0 + 1) % 72; w = f - np.floor(f)
    return (1 - w) * _PROFS[i0] + w * _PROFS[i1]

def _zone_drop(h_eff, lam):
    """array [el, az72]: site elevation minus mean ground over [0.5d, 1.5d].
    d = max(specular point h/tan(el), Fresnel-zone scale lam/(4 sin^2 el))."""
    out = np.zeros((90, NAZ))
    for ie, el in enumerate(_ELS):
        e = np.radians(max(el, 1))
        d = max(h_eff / np.tan(e), lam / (4 * np.sin(e) ** 2))
        lo, hi = np.clip(0.5 * d, 30, 2000), np.clip(1.5 * d, 60, 3000)
        m = (_R >= lo) & (_R <= hi)
        if not m.any(): m = np.array([np.argmin(np.abs(_R - d))])
        nearfade = float(np.clip(d / 60.0, 0, 1))   # rays landing <60 m see the mesa top
        for ia in range(NAZ):
            out[ie, ia] = (_Z0 - float(np.mean(_profile_at(ia)[m]))) * nearfade
    # lateral Fresnel width: smooth ~ +-7 deg in azimuth (Gaussian, wrapped)
    out = _azsmooth(out, 3.5)
    # As elevation -> 90 deg the specular point moves directly beneath the
    # antenna and the Fresnel zone becomes a disc centred on it: the same ground
    # for every azimuth. Converge the weight onto its azimuthal mean over
    # 40-85 deg so the composite pattern is single-valued at the zenith
    # (an azimuth-dependent weight there produced 2-4 dB seams where the two
    # halves of a polar elevation cut met). DX angles (<40 deg) are untouched.
    s = np.clip((_ELS - 40.0) / 45.0, 0.0, 1.0)[:, None]
    out = (1.0 - s) * out + s * out.mean(axis=1, keepdims=True)
    return out

_PROFS = (np.roll(_PROF, 1, axis=0) + _PROF + np.roll(_PROF, -1, axis=0)) / 3.0

def _azsmooth(a, sigma_deg):
    n = a.shape[1]
    half = max(1, int(3 * sigma_deg * n / 360))
    x = np.arange(-half, half + 1) * (360.0 / n)
    k = np.exp(-0.5 * (x / sigma_deg) ** 2); k /= k.sum()
    pad = np.concatenate([a[:, -half:], a, a[:, :half]], axis=1)
    out = np.empty_like(a)
    for i in range(a.shape[0]):
        out[i] = np.convolve(pad[i], k, mode="valid")
    return out

_CACHE = {}
_HOR = _T["hor_s"]; _DHOR = _T["dhor_s"]; _AZT = _T["az"]

def kedge(lam):
    """Knife-edge loss grid [el, az72] from the smoothed horizon mask, with
    lateral (azimuth) Fresnel smoothing — real diffraction has beam width."""
    key = ("k", round(lam, 2))
    if key in _CACHE: return _CACHE[key]
    L = np.zeros((90, NAZ))
    for ia in range(NAZ):
        f = (ia % 360) / 5.0
        i0 = int(np.floor(f)) % 72; i1 = (i0 + 1) % 72; w = f - np.floor(f)
        hh = (1 - w) * _HOR[i0] + w * _HOR[i1]
        dd = np.exp((1 - w) * np.log(_DHOR[i0]) + w * np.log(_DHOR[i1]))
        nu = np.radians(hh - _ELS) * np.sqrt(2 * dd / lam)
        m = nu > -0.78
        li = np.zeros(90)
        li[m] = 6.9 + 20 * np.log10(np.sqrt((nu[m] - 0.1) ** 2 + 1) + nu[m] - 0.1)
        L[:, ia] = np.clip(li, 0, 25)
    L = _azsmooth(L, 3.5)
    _CACHE[key] = L
    return L
def w_mesa(h_eff, lam, full_drop=8.0):
    key = ("m", round(h_eff, 1), round(lam, 2))
    if key not in _CACHE:
        _CACHE[key] = np.clip(_zone_drop(h_eff, lam) / full_drop, 0, 1)
    return _CACHE[key]

def w_rise(h_eff, lam, full_rise=5.5):
    key = ("r", round(h_eff, 1), round(lam, 2))
    if key not in _CACHE:
        _CACHE[key] = np.clip(-_zone_drop(h_eff, lam) / full_rise, 0, 1)
    return _CACHE[key]
