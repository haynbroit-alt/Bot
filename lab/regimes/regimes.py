"""RECONNAÎTRE LE RÉGIME : savoir dans quel type de marché on est, quelle stratégie y a marché, et quand ne rien faire.
PRÉ-ENREGISTRÉ AVANT LECTURE (fixé ici, non modifié après) :
- Régime à la clôture t (aucun regard vers l'avenir) : tendance = indice équipondéré de l'univers au-dessus/en dessous de sa moyenne 50 j ; volatilité = écart-type 20 j de l'indice
  au-dessus/en dessous de sa médiane croissante. 4 régimes. Aucun autre paramètre n'est essayé.
- 5 stratégies, achat au comptant seulement, équipondérées : TOUJOURS (indice), TENDANCE (indice si > MA50 sinon cash), MOMENTUM (20 % meilleurs sur 20 j), REBOND (20 % pires sur 5 j), CASH.
- Coût : 0,25 % par unité de rotation (un sens). Entrée à l'ouverture t+1, sortie ouverture t+2 (comme le labo). Univers : crypto liquide (médiane 30 j de volume >= 1 M$).
- Découverte = 60 % premiers jours : pour chaque régime on choisit la stratégie de plus forte moyenne NETTE (CASH = 0 incluse : « ne rien faire »). Verdict sur les 40 % derniers jours, jamais vus.
- Test : le choix par régime bat-il la meilleure stratégie UNIQUE ? Nul = décalage circulaire des étiquettes de régime (garde leur persistance), 2000 tirages. 1 seul test d'en-tête.
- Biais connus : actifs survivants, UN SEUL cycle de marché, régimes peu nombreux donc très peu de périodes indépendantes."""
import sys, math, json
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D))
C, O, QV = D["C"], D["O"], D["QV"]; cols = [c for c in C.columns if c not in excl]
C, O, QV = C[cols], O[cols], QV[cols]
y = O.shift(-2) / O.shift(-1) - 1                                    # rendement tenu pendant le jour t+1
r = C.pct_change(fill_method=None)
liq = QV.rolling(30).median() >= 1e6; ok = liq & C.notna() & y.notna()
yy = y.where(ok)
idx = r.where(liq).mean(axis=1).fillna(0); IDX = (1 + idx).cumprod()
tend = IDX > IDX.rolling(50).mean(); vol = idx.rolling(20).std(); volh = vol > vol.expanding(100).median()
reg = (tend.astype(int) * 2 + volh.astype(int)).where(vol.notna() & IDX.rolling(50).mean().notna())
NOM = {0: "baisse/calme", 1: "baisse/agité", 2: "hausse/calme", 3: "hausse/agité"}
def poids_eg(mask):
    m = mask & ok; n = m.sum(axis=1).replace(0, np.nan); return m.div(n, axis=0).fillna(0)
W = {}
W["TOUJOURS"] = poids_eg(ok)
W["TENDANCE"] = W["TOUJOURS"].mul(tend.astype(float), axis=0)
mom = C.pct_change(20, fill_method=None).where(ok); W["MOMENTUM"] = poids_eg(mom.rank(axis=1, pct=True) >= 0.8)
reb = C.pct_change(5, fill_method=None).where(ok); W["REBOND"] = poids_eg(reb.rank(axis=1, pct=True) <= 0.2)
W["CASH"] = W["TOUJOURS"] * 0
COUT = 0.0025
def net(w):
    brut = (w * yy.fillna(0)).sum(axis=1); rot = w.diff().abs().sum(axis=1).fillna(0)
    return brut - COUT * rot
R = pd.DataFrame({k: net(w) for k, w in W.items()})
valide = reg.notna(); n = len(R); start = reg.first_valid_index(); T = [t for t in R.index if valide[t] and t < n - 2]
R, reg = R.loc[T], reg.loc[T].astype(int); cut = int(0.6 * len(T)); dis, hol = R.iloc[:cut], R.iloc[cut:]; rd, rh = reg.iloc[:cut], reg.iloc[cut:]
out = []; P = lambda s: out.append(s); print_ = lambda s: (print(s), P(s))
print_(f"jours valides {len(T)} (découverte {cut}, hors-échantillon {len(T)-cut}) ; empreinte données {emp} ; actifs {len(cols)}")
choix = {}
print_("\nRÉGIME / STRATÉGIE : rendement net moyen par jour en %  [découverte | hors-échantillon]   (jours)")
for g in range(4):
    a, b = dis[rd == g], hol[rh == g]
    ligne = "  ".join(f"{k[:5]} {100*a[k].mean():+.3f}|{100*b[k].mean() if len(b) else float('nan'):+.3f}" for k in R.columns)
    print_(f"{NOM[g]:13s} ({len(a):4d}|{len(b):4d}) {ligne}")
    choix[g] = a.mean().idxmax()
print_("\nChoix fait en découverte : " + ", ".join(f"{NOM[g]}→{choix[g]}" for g in range(4)))
def meta(labels, ch): return pd.Series([hol[ch[l]].iloc[i] for i, l in enumerate(labels)], index=hol.index)
M = meta(rh.values, choix)
uni = dis.mean().drop("CASH").idxmax(); U = hol[uni]
def ann(x): return 365 * x.mean()
def dd(x): c = (1 + x).cumprod(); return float((c / c.cummax() - 1).min())
def sharpe(x): return math.sqrt(365) * x.mean() / x.std() if x.std() > 0 else float("nan")
print_(f"\nHORS-ÉCHANTILLON (jours jamais vus) :")
for nom, s in (("MÉTA (choix par régime)", M), (f"MEILLEURE UNIQUE ({uni})", U), ("TOUJOURS (indice)", hol['TOUJOURS']), ("CASH", hol['CASH']), ("TENDANCE seule (règle simple)", hol['TENDANCE'])):
    print_(f"  {nom:32s} rendement annualisé {100*ann(s):+7.1f} %  Sharpe {sharpe(s):+.2f}  pire chute {100*dd(s):6.1f} %")
print_(f"  jours « ne rien faire » (CASH) dans le méta : {100*np.mean([choix[l]=='CASH' for l in rh.values]):.0f} %")
obs = M.mean() - U.mean(); rng = np.random.default_rng(1); cnt = 0; N = 2000; lab = rh.values; m = len(lab)
for _ in range(N):
    k = int(rng.integers(1, m)); cnt += (meta(np.roll(lab, k), choix).mean() - U.mean()) >= obs
p = (1 + cnt) / (1 + N)
print_(f"\nTEST D'EN-TÊTE : le méta bat-il la meilleure unique ? différence {100*365*obs:+.1f} %/an, p (décalage circulaire des régimes) = {p:.3f}")
v = "NON PROUVÉ" if p >= 0.05 or obs <= 0 else "PASSE le test unique (reste à confirmer en avant, 1 seul cycle)"
print_("VERDICT : " + v)
open(sys.argv[2], "w").write("\n".join(out) + "\n")

if len(sys.argv) > 3: R.to_csv(sys.argv[3])
