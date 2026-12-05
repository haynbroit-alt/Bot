"""Attaque des 3 règles de tendance du tournoi : coût x1/x5/x10, Sharpe par année, comparaison à B0. Aucun réglage nouveau."""
import numpy as np, sys
sys.path.insert(0, "lab")
import tournoi as T
names, C = T.charge()
T.JOUR0 = 0
R = T.rend(C); M = ~np.isnan(R)
dispo = M.sum(0) >= 3; debut = int(np.argmax(dispo))
d0 = 17400  # repère approx ; années déduites ci-dessous via index/365
S = {"B0 garder": T.s_hold, "S1 tendance 30 j": T.s_tsmom, "S2 MM 10/50": T.s_sma, "S3 cassure 20 j": T.s_donchian}
for mult in (1, 5, 10):
    T.COUT = 0.002 * mult
    print(f"\n--- coût x{mult} (aller-retour {0.2*mult:.1f} %/unité de rotation)")
    for nm, f in S.items():
        P = np.nan_to_num(T.par_actif(C, f)); x, W = T.portefeuille(P, R, M); x = x[debut:]
        ans = [T.sharpe(x[i:i+365]) for i in range(0, len(x) - 200, 365)]
        print(f"{nm:18s} Sharpe {T.sharpe(x):+.2f}  rend. total log {x.sum():+.2f}  pire drawdown {np.min(np.cumsum(x)-np.maximum.accumulate(np.cumsum(x))):+.2f}  par tranche de 365 j: " + " ".join(f"{a:+.1f}" for a in ans))
