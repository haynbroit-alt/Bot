"""Attaque du signal économiquement le plus fort du laboratoire : min30 (pire jour sur 30 j, long le tiers au pire jour le moins mauvais), h=7.
Fixé d'avance : (1) découpage par année, (2) univers plus liquide (>= 10 M$/jour), (3) coût x1/x4, (4) décalage d'un jour de l'entrée."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); S = L.signaux(D); h = 7
x = S["min30"]
for nom, seuil, dec in (("univers 1 M$", 1e6, 0), ("univers 10 M$", 1e7, 0), ("univers 1 M$, entrée +1 jour", 1e6, 1)):
    U = L.masque(D) & (D["QV"].rolling(30).median() >= seuil)
    y = D["O"].shift(-(1 + dec + h)) / D["O"].shift(-(1 + dec)) - 1
    cut = L.coupe(U, h); a = L.economie(x, y, U, h, cut, sens=1)
    e = L.resume_eco(a, h, 1); e4 = L.resume_eco(a, h, 4)
    print(f"{nom:30s} holdout n={e['n_periodes']}  excès net/an {e['exces_annuel']:+.1%} IC95 [{e['ic95_annuel'][0]:+.1%};{e['ic95_annuel'][1]:+.1%}]  brut {e['brut_annuel']:+.1%}  coût x4 {e4['exces_annuel']:+.1%}")
# par année sur toute la période (découverte comprise : information, pas preuve)
U = L.masque(D); y = L.cible(D, h); a = L.economie(x, y, U, h, L.coupe(U, h, 0.0) + 1, sens=1)
idx = [t for t in range(L.coupe(U, h, 0.0) + 1, len(x) - h - 2, h)]
ex = (a[:, 0] - a[:, 2]) - (a[:, 1] - a[:, 3])
ann = pd.Series(ex, index=[pd.Timestamp("1970-01-01") + pd.Timedelta(days=d0 + t) for t in idx[:len(ex)]])
print("\nExcès net par période de 7 j, moyenne annualisée par année (information):")
for yr, g in ann.groupby(ann.index.year): print(f"  {yr}: {g.mean()*365/h:+.1%}  (n={len(g)}, part >0 {np.mean(g>0):.2f})")
