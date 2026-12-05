"""ATTAQUE de S7 (effet loterie / MAX30). Questions : (1) est-ce juste la volatilité déguisée ? IC de MAX résiduel après retrait du rang de volatilité 30 j ; (2) tradable en achat comptant seul ?
panier des 20 % au plus petit MAX30 vs panier équipondéré de l'univers, rebalancé chaque semaine, coût 0,25 %/rotation ; découverte/hors-échantillon 60/40 ; blocs de 4 semaines ; 2 tests."""
import sys, math
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D)); cols = [c for c in D["C"].columns if c not in excl]
C, O, QV = D["C"][cols], D["O"][cols], D["QV"][cols]; r = C.pct_change(fill_method=None); liq = QV.rolling(30).median() >= 1e6; rl = r.where(liq)
mx = rl.rolling(30).max(); vol = rl.rolling(30).std(); T = len(C); wk = list(range(40, T - 8, 7)); ic_raw, ic_res, rows = [], [], []; prev = None; COUT = 0.0025
for t in wk:
    y = (O.iloc[t + 8] / O.iloc[t + 1] - 1).where(liq.iloc[t]); x = mx.iloc[t]; v = vol.iloc[t]; m = x.notna() & y.notna() & v.notna()
    if m.sum() < 30: continue
    rx, rv, ry = x[m].rank(), v[m].rank(), y[m].rank(); ic_raw.append(rx.corr(ry))
    b = np.polyfit(rv, rx, 1); res = rx - np.polyval(b, rv); ic_res.append(res.corr(ry))
    k = max(5, int(0.2 * m.sum())); low = set(rx.nsmallest(k).index); allp = set(y[m].index)
    w_low = pd.Series(1 / len(low), index=list(low)); w_all = pd.Series(1 / len(allp), index=list(allp))
    rot_l = 1.0 if prev is None else (w_low.reindex(prev[0].index.union(w_low.index), fill_value=0) - prev[0].reindex(prev[0].index.union(w_low.index), fill_value=0)).abs().sum()
    rot_a = 0.1
    yl = y[m]; rows.append((t, (w_low * yl[list(low)]).sum() - COUT * rot_l, (w_all * yl).sum() - COUT * rot_a)); prev = (w_low,)
R = pd.DataFrame(rows, columns=["t", "low", "all"]).set_index("t"); k = int(0.6 * len(R)); k2 = int(0.6 * len(ic_raw))
def tb(x, bl=4): g = pd.Series(np.asarray(x)).groupby(np.arange(len(x)) // bl).mean(); return g.mean() / (g.std() / math.sqrt(len(g)))
d = R["low"] - R["all"]
print(f"données {emp}; semaines {len(R)}; découverte {k}, hors-échantillon {len(R)-k}")
print(f"(1) IC MAX brut hors-éch. {np.mean(ic_raw[k2:]):+.4f} (t {tb(ic_raw[k2:]):+.2f}) ; IC résiduel après retrait de la volatilité {np.mean(ic_res[k2:]):+.4f} (t {tb(ic_res[k2:]):+.2f}) ; découverte résiduel {np.mean(ic_res[:k2]):+.4f}")
print(f"(2) achat comptant, panier 20 % au plus petit MAX30, net de coûts : rend. hebdo moyen hors-éch. panier {100*R['low'][k:].mean():+.2f} % vs univers {100*R['all'][k:].mean():+.2f} % ; différence {100*d[k:].mean():+.3f} %/sem (t par blocs {tb(d[k:].values):+.2f}) ; découverte {100*d[:k].mean():+.3f} %/sem")
print(f"    annualisé : panier {52*100*R['low'][k:].mean():+.0f} %, univers {52*100*R['all'][k:].mean():+.0f} %")
