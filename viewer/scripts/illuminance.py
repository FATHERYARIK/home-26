"""Direct light estimate from the current web source, in mm and lux."""
import math
import numpy as np
K, O, Bed, H = "26-33", "26-34", "26-35", "26-32"

def make_points(a, b):
    return (
        np.array(
            np.meshgrid(
                *[np.linspace(x, y, 9) if x != y else [x] for x, y in zip(a, b)], indexing="ij"
            )
        )
        .reshape(3, -1)
        .T.astype(float)
    )


def source(r):
    """Composite midpoint quadrature along the long axis, cosine-power lobe normalized over hemisphere."""
    o = np.array(r["origin"], float)
    if r.get("spot"):
        ax = r["target"] - o
        return o[None, :], ax / np.linalg.norm(ax), r["lumens"], r["beam"]
    axis = 2 if r["wall"] else (0 if r["rect"][3] > r["rect"][4] else 1)
    length = r["length"]
    count = max(3, math.ceil(length / 35))
    pts = o + (((np.arange(count) + 0.5) / count - 0.5) * length)[:, None] * np.eye(3)[axis]
    normal = [1 if r["code"] == "В2" else -1, 0, 0] if r["wall"] else [0, 0, -1]
    return pts, np.array(normal), r["flux_per_m"] * length / 1000, r.get("beam_fwhm", 120)


def visibility(P, S, boxes):
    """Slab test all finite source/receiver segments against conservatively boxed objects."""
    lo = np.minimum(P.min(0), S.min(0))
    hi = np.maximum(P.max(0), S.max(0))
    inv = 1 / np.where(abs(S[None] - P[:, None]) < 1e-8, 1e-8, S[None] - P[:, None])
    visible = np.ones(inv.shape[:2], bool)
    for a, b in boxes:
        if (b <= lo).any() or (a >= hi).any():
            continue
        ta = (a - P)[:, None] * inv
        tb = (b - P)[:, None] * inv
        t0 = np.maximum(np.minimum(ta, tb).max(2), 1e-6)
        t1 = np.minimum(np.maximum(ta, tb).min(2), 0.999999)
        visible &= t0 >= t1
    return visible


def matrix(P, n, subset, geometry):
    cols = []
    for r in subset:
        S, ax, flux, angle = source(r)
        L = (S[None] - P[:, None]) / 1000
        D = np.maximum(np.linalg.norm(L, axis=2), 0.00001)
        incidence = np.maximum(0, L @ n / D)
        if not incidence.any():
            cols.append(np.zeros(len(P)))
            continue
        cost = np.clip(-L @ ax / D, -1, 1)
        if r.get("spot"):
            a, b = map(math.cos, [math.radians(angle * 0.5), math.radians(angle * 0.275)])
            weight = np.clip((cost - a) / (b - a), 0, 1) / (math.tau * (1 - (a + b) / 2))
        else:
            exponent = math.log(0.5) / math.log(math.cos(math.radians(angle / 2)))
            weight = np.maximum(cost, 0) ** exponent * (exponent + 1) / math.tau
        contrib = weight * incidence * flux / len(S) / D**2
        if contrib.any():
            contrib *= visibility(P, S, geometry)
        cols.append(contrib.sum(1))
    return np.array(cols).T


def calc(data,fixtures):
 # Screens and cabinets are conservative boxes. No interreflections or daylight.
 boxes=[]
 for p in data.values():
    k=p['key'];v=np.array(p['box'])
    if (k!='L16-Visor' and k.startswith(('led-','guide-','fabric-','hang-','line-','pendant-','accent-','L16-','V14-Light','V13-Tall-doors','V13-Upper-doors'))or k in ('Wall','Door','Window','Slab','Morph','quartz','bar','office-lamp','bedroom-lamp','monitor-bar','V14-Books','V14-Awards','V14-Objects')):continue
    if max(v[3:]-v[:3])<135:continue
    boxes.append((v[:3],v[3:]))
 hallmask=[(np.array([5100,5786,0]),np.array([9089,8450,2540]))]
 screens=[(np.array([9025,1670,750]),np.array([9035,1680,891]))]
 checks=[
 (K,'Нарезка',[10570,1460,902],[10900,2110,902],1),
 (K,'Мойка',[10625,2205,902],[10940,2525,902],1),
 (K,'Варочная поверхность',[10600,1115,910],[11000,1385,910],1),
 (K,'У СВЧ',[10560,2667,902],[11025,3020,902],5),
 (K,'Стол у окна',[8970,1300,752],[9270,1570,752],4),
 (K,'Стол у дивана',[8970,1780,752],[9270,2050,752],4),
 (K,'Стол у кухни',[9290,1540,752],[9560,1810,752],4),
 (O,'Клавиатура днём',[5540,649,786],[5681,975,786],1),
 (O,'Клавиатура поздно',[5540,649,786],[5681,975,786],6),
 (Bed,'Стол спальни',[290,340,810],[925,640,810],1),
 (Bed,'Книга на кровати',[3450,1695,698],[3630,1925,698],8),
 (Bed,'Долгое чтение',[3450,1695,698],[3630,1925,698],13),
 (H,'Прихожая',[9930,6100,12],[10740,8020,12],1),
 (H,'Коридор',[5270,4800,12],[9700,5460,12],1),
 ('36','Перед стиркой',[3420,4960,12],[4510,5720,12],12),
 ('36','Средняя полка',[4035,5990,1032],[4565,6020,1032],12),
 ('38','Ванная у зеркала',[7010,6570,1400],[7010,6800,1770],10,[-1,0,0]),
 ('38','Ванная, пол',[6950,6100,12],[7960,7220,12],1),
 ('37','Уборная, пол',[5545,6050,12],[6090,6650,12],1)]
 result=[]
 for room,name,a,b,i,*vec in checks:
    P=make_points(a,b)
    if name=='Ванная, пол':
        basket=np.array([p['box'] for p in data.values() if p['key']=='Bath16-Basket'])
        occupied=((P[:,:2]>=basket[:,:2].min(0)) & (P[:,:2]<=basket[:,3:5].max(0))).all(1)
        P=P[~occupied]

    lights=[q for q in fixtures if q['room']==room]
    coeff=matrix(P,np.array(vec[0] if vec else [0,0,1]),lights,boxes+(screens if room==K else hallmask if room==H else []))*.8
    e=coeff@np.array([l['scenes'] for l in lights])/100

    result.append(dict(name=name,i=i,grid=[a,b],mean=e.mean(0).round(1).tolist(),low=e.min(0).round(1).tolist(),high=e.max(0).round(1).tolist(),values=e[:,i].round().astype(int).tolist()))
 return result
