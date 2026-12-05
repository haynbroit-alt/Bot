"""Test de signal sur historique horaire (jusqu'à ~41 j par pool). HYPOTHÈSES FIXÉES AVANT LECTURE (05/12/2026, 16 h) :
  H1 momentum    : rendement passé 24 h  -> rendement futur 24 h, corrélation de rang > 0
  H2 pompe+retour: si rendement passé 24 h >= +50 %, rendement futur 24 h < 0 (moyenne)
  H3 volume      : volume des 6 dernières h / médiane des volumes horaires des 7 j précédents -> rendement futur 24 h, corrélation de rang (signe libre)
3 tests -> seuil de Bonferroni 0,05/3 = 0,0167 (bilatéral). Échantillons NON chevauchants (un point par pool et par 24 h). IC et p par rééchantillonnage de POOLS.
Biais connu et NON corrigeable ici : survie (on ne voit que des pools encore actifs). Fenêtre : un seul régime de marché."""
import json, math, random, statistics, sys
d = json.load(open(sys.argv[1]))
def rang(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x)
    for k, i in enumerate(o): r[i] = k
    return r
def spearman(x, y):
    if len(x) < 10: return float("nan")
    return statistics.correlation(rang(x), rang(y))
pts = {}   # pool -> liste (r24, vol_ratio, fwd24)
for a, v in d.items():
    b = v["bougies"]; c = [x[4] for x in b]; vol = [x[5] for x in b]
    if len(c) < 24 * 9 or min(c) <= 0: continue
    L = []
    for t in range(24 * 8, len(c) - 24, 24):
        med = statistics.median(vol[t - 24 * 7:t]) or 1e-9
        L.append((math.log(c[t] / c[t - 24]), sum(vol[t - 6:t]) / 6 / med, math.log(c[t + 24] / c[t])))
    if L: pts[a] = L
pools = list(pts); N = sum(len(v) for v in pts.values())
print(f"{len(pools)} pools, {N} points non chevauchants ; rendement futur 24 h moyen (log) {statistics.fmean(p[2] for L in pts.values() for p in L):+.4f}")
def stat(ch, h):
    P = [p for a in ch for p in pts[a]]
    if h == 1: return spearman([p[0] for p in P], [p[2] for p in P])
    if h == 3: return spearman([p[1] for p in P], [p[2] for p in P])
    S = [p[2] for p in P if p[0] >= 0.405]            # ln(1,5)
    return statistics.fmean(S) if len(S) >= 5 else float("nan")
rng = random.Random(1)
for h, nom in ((1, "H1 momentum (rang)"), (2, "H2 retour après +50 % (moyenne fwd)"), (3, "H3 volume (rang)")):
    obs = stat(pools, h); bs = []
    for _ in range(3000):
        v = stat([rng.choice(pools) for _ in pools], h)
        if v == v: bs.append(v)
    bs.sort(); lo, hi = bs[int(.025 * len(bs))], bs[int(.975 * len(bs))]
    # p bilatéral par bootstrap (approx.) : proportion de rééchantillons de signe opposé à l'observation
    p = 2 * min(sum(b <= 0 for b in bs), sum(b >= 0 for b in bs)) / len(bs)
    n_ev = sum(1 for L in pts.values() for q in L if q[0] >= 0.405) if h == 2 else None
    print(f"{nom:40s}: {obs:+.4f}  IC95 [{lo:+.4f}, {hi:+.4f}]  p≈{p:.3f}  {'(événements : %d)' % n_ev if n_ev is not None else ''}  -> {'SIGNIFICATIF (Bonferroni)' if p < 0.0167 else 'non significatif'}")
