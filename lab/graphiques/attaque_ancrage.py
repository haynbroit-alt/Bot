"""ATTAQUE de H3 (ancrage au plus haut 365 j) : est-ce du momentum ou de la volatilité déguisés ? IC de la proximité RÉSIDUELLE après retrait (régression de rang) du momentum 60 j et de la volatilité 30 j ; hors-échantillon 40 % ; blocs de 4 semaines."""
import sys, math
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D)); cols = [c for c in D["C"].columns if c not in excl]
C, O, QV = (D[k][cols] for k in ("C", "O", "QV")); liq = QV.rolling(30).median() >= 1e6; T = len(C); r = C.pct_change(fill_method=None)
prox = (C / C.rolling(365, min_periods=200).max()).where(liq); mom = C.pct_change(60, fill_method=None).where(liq); vol = r.rolling(30).std().where(liq)
raw, res, mo = [], [], []
for t in range(210, T - 8, 7):
    yy = ((O.iloc[t + 8] / O.iloc[t + 1]) - 1).where(liq.iloc[t]); m = prox.iloc[t].notna() & yy.notna() & mom.iloc[t].notna() & vol.iloc[t].notna()
    if m.sum() < 30: continue
    x, ry = prox.iloc[t][m].rank(), yy[m].rank(); Z = np.column_stack([np.ones(m.sum()), mom.iloc[t][m].rank(), vol.iloc[t][m].rank()])
    b = np.linalg.lstsq(Z, x.values, rcond=None)[0]; e = pd.Series(x.values - Z @ b, index=x.index)
    raw.append(x.corr(ry)); res.append(e.corr(ry)); mo.append(mom.iloc[t][m].rank().corr(ry))
raw, res, mo = map(np.array, (raw, res, mo)); k = int(0.6 * len(raw))
def tb(a, bl=4): g = pd.Series(a).groupby(np.arange(len(a)) // bl).mean(); return g.mean() / (g.std() / math.sqrt(len(g)))
print(f"données {emp}; semaines {len(raw)} (hors-éch. {len(raw)-k})")
print(f"IC proximité brut : hors-éch. {raw[k:].mean():+.4f} (t {tb(raw[k:]):+.2f}) ; momentum 60 j seul : {mo[k:].mean():+.4f} (t {tb(mo[k:]):+.2f})")
print(f"IC proximité RÉSIDUEL (sans momentum ni volatilité) : découverte {res[:k].mean():+.4f}, hors-éch. {res[k:].mean():+.4f} (t {tb(res[k:]):+.2f})")
