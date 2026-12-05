"""MÉCANISMES, pas seulement corrélations : deux canaux CAUSAUX plausibles, avec des données INDÉPENDANTES du prix.
PRÉ-ENREGISTRÉ (signe et seuils fixés avant lecture ; 4 tests -> Bonferroni 0,05/4 = 0,0125).
A. FLUX DE CAPITAUX (macro-économie/monnaie) : la croissance de l'offre de stablecoins (DefiLlama, USD) sur 28 j = argent frais entrant ; attendu : rendement futur de l'indice sur 28 j (+).
   Diagnostic de CAUSALITÉ DE DIRECTION : on compare corr(flux passé -> prix futur) à corr(prix passé -> flux futur). Si le prix précède le flux, le canal « l'argent fait monter » est contredit (le flux suit le prix).
B. FLUX D'ORDRES (microstructure, Kyle) : déséquilibre acheteur-agresseur = taker_buy_quote / quote_volume (Binance), moyenne 3 j. Attendu (+) : plus d'achats agressifs -> rendement du jour suivant.
   B1 série temporelle sur l'indice équipondéré ; B2 transversal : IC de rang par jour, puis achat des 20 % de plus fort déséquilibre, net de coûts 0,25 %/rotation.
Nuls : décalage circulaire. Découverte 60 % / hors-échantillon 40 %. Biais : survivants, un cycle, offre de stablecoins croissante sur toute la période (tendance : on utilise la CROISSANCE et on retire la moyenne)."""
import sys, json, math
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D)); cols = [c for c in D["C"].columns if c not in excl]
C, O, QV, TBQ = D["C"][cols], D["O"][cols], D["QV"][cols], D["TBQ"][cols]; r = C.pct_change(fill_method=None); liq = QV.rolling(30).median() >= 1e6; rl = r.where(liq)
idx = rl.mean(axis=1); T = len(C); out = []
def pr(s): print(s); out.append(s)
NT = 4; seuil = 0.05 / NT; rng = np.random.default_rng(0)
def rho(a, b): m = ~(np.isnan(a) | np.isnan(b)); return float(pd.Series(a[m]).corr(pd.Series(b[m]), method="spearman")) if m.sum() > 10 else float("nan")
def pcirc(a, b, obs, N=3000):
    k = len(a); c = 0
    for _ in range(N): s = int(rng.integers(max(2, k // 10), k - max(2, k // 10))); c += rho(np.roll(a, s), b) >= obs
    return (1 + c) / (1 + N)
# ---------- A
S = json.load(open(sys.argv[2])); sup = pd.Series({int(x["date"]) // 86400: x["totalCirculatingUSD"]["peggedUSD"] for x in S if x.get("totalCirculatingUSD", {}).get("peggedUSD")})
days = np.arange(T) + d0; supd = sup.reindex(days).ffill().values; logidx = np.log((1 + idx.fillna(0)).cumprod().values)
pts = list(range(60, T - 29, 28)); fl = np.array([math.log(supd[t] / supd[t - 28]) for t in pts]); fl = fl - pd.Series(fl).expanding(8).mean().shift(1).bfill().values
fut = np.array([logidx[t + 28] - logidx[t] for t in pts]); past = np.array([logidx[t] - logidx[t - 28] for t in pts]); futfl = np.array([math.log(supd[t + 28] / supd[t]) for t in pts])
n = len(pts); cut = int(0.6 * n)
rd, rh = rho(fl[:cut], fut[:cut]), rho(fl[cut:], fut[cut:]); pA = pcirc(fl[cut:], fut[cut:], rh)
back = rho(past[cut:], futfl[cut:]); pr(f"données {emp}; stablecoins DefiLlama ({len(sup)} jours) ; {n} points non chevauchants de 28 j (découverte {cut}, hors-échantillon {n-cut})")
pr(f"A. flux stablecoins (croissance 28 j, moins sa moyenne passée) -> rendement indice des 28 j suivants : rho découverte {rd:+.3f}, hors-éch. {rh:+.3f}, p circ. {pA:.4f}  -> {'SURVIT' if rd>0 and rh>0 and pA<seuil else '—'}")
pr(f"   DIRECTION : prix passé -> flux futur : rho hors-éch. {back:+.3f}  (si > flux->prix, le prix PRÉCÈDE l'argent : causalité inverse) ; sur tout l'échantillon flux->prix {rho(fl,fut):+.3f} vs prix->flux {rho(past,futfl):+.3f}")
# ---------- B
imb = (TBQ / QV).where(liq); im3 = imb.rolling(3).mean(); y1 = O.shift(-2) / O.shift(-1) - 1; y1 = y1.where(liq)
ti = im3.mean(axis=1); ty = y1.mean(axis=1); m = ti.notna() & ty.notna(); a, b = ti[m].values, ty[m].values; k = int(0.6 * len(a))
rd, rh = rho(a[:k], b[:k]), rho(a[k:], b[k:]); pB1 = pcirc(a[k:], b[k:], rh)
pr(f"B1. déséquilibre acheteur de l'indice (3 j) -> rendement indice du lendemain : rho découverte {rd:+.3f}, hors-éch. {rh:+.3f}, p circ. {pB1:.4f}  -> {'SURVIT' if rd>0 and rh>0 and pB1<seuil else '—'}")
ics = []; ret = []; prev = None; COUT = 0.0025
for t in range(60, T - 3):
    x, y = im3.iloc[t], y1.iloc[t]; mm = x.notna() & y.notna()
    if mm.sum() < 30: continue
    ics.append((t, x[mm].rank().corr(y[mm].rank())))
    kk = max(5, int(0.2 * mm.sum())); top = x[mm].nlargest(kk).index; w = pd.Series(1 / kk, index=top)
    rot = 1.0 if prev is None else w.reindex(w.index.union(prev.index), fill_value=0).sub(prev.reindex(w.index.union(prev.index), fill_value=0)).abs().sum()
    ret.append((t, y[top].mean() - COUT * rot, y[mm].mean() - COUT * 0.05)); prev = w
ics = pd.DataFrame(ics, columns=["t", "ic"]); R = pd.DataFrame(ret, columns=["t", "top", "all"]); k2 = int(0.6 * len(ics)); k3 = int(0.6 * len(R))
def tb(x, bl=10): g = pd.Series(np.asarray(x)).groupby(np.arange(len(x)) // bl).mean(); return g.mean() / (g.std() / math.sqrt(len(g)))
pr(f"B2. IC de rang du déséquilibre (3 j) -> rendement du lendemain : découverte {ics.ic[:k2].mean():+.4f}, hors-éch. {ics.ic[k2:].mean():+.4f} (t blocs 10 j {tb(ics.ic[k2:].values):+.2f})")
dd = R["top"] - R["all"]
pr(f"    achat comptant des 20 % plus forts déséquilibres, net de coûts : par jour {100*R['top'][k3:].mean():+.3f} % vs univers {100*R['all'][k3:].mean():+.3f} % ; différence {100*dd[k3:].mean():+.3f} %/jour (t {tb(dd[k3:].values):+.2f}) ; découverte {100*dd[:k3].mean():+.3f}")
pr(f"    même différence AVANT coûts de rotation : {100*(dd[k3:].mean()+COUT*1.0*0.7):+.3f} %/jour (indicatif : rotation moyenne ~70 %/jour)")
open(sys.argv[3], "w").write("\n".join(out) + "\n")
