"""CROISEMENT DES SCIENCES : chaque idée vient d'une discipline, devient un signal mesurable, est testée contre un nul honnête.
PRÉ-ENREGISTRÉ (signe attendu écrit AVANT lecture) ; 17 tests -> Bonferroni 0,05/17. Échantillon NON chevauchant (un point tous les 20 jours), découverte 60 % / hors-échantillon 40 %.
Critère de survie : signe attendu en découverte ET en hors-échantillon, p circulaire hors-échantillon < 0,05/17.
S1 CYBERNÉTIQUE/systèmes complexes (ralentissement critique) : autocorrélation lag-1 de l'indice sur 60 j  -> avant un krach : attendu  ret20 (-), vol20 (+), dd20 (-)
S2 PHYSIQUE (variance qui monte) : vol20/vol60 de l'indice -> ret20 (-), vol20 (+), dd20 (-)
S3 MATHS/matrices aléatoires + ÉCONOMIE (ratio d'absorption) : part de variance de la 1re valeur propre de la corrélation 60 j -> ret20 (-), vol20 (+), dd20 (-)
S4 SOCIOLOGIE/psychologie (moutonnerie) : dispersion transversale basse sur 20 j -> ret20 (+ si dispersion haute), vol20 (-), dd20 (+)   [signal = dispersion]
S5 THÉORIE DE L'INFORMATION : entropie de permutation (ordre 4) de l'indice sur 60 j (basse = ordre/prévisibilité) -> ret20 (+ avec entropie), vol20 (-), dd20 (+)
S6 BIOLOGIE/épidémiologie (contagion, auto-excitation de Hawkes) : nombre d'actifs avec chute <= -8 % aujourd'hui prédit celui de demain (autocorrélation lag-1, test sur toute la série, signe +)
S7 PSYCHOLOGIE/neurosciences (goût de la loterie) : transversal hebdo, actifs au plus gros gain maximal 30 j sous-performent la semaine suivante : IC de rang (MAX30, rendement 7 j futur), signe (-)
Biais : survivants, un cycle, échantillon de ~170 points -> puissance faible : l'absence de preuve n'est pas une preuve d'absence."""
import sys, math, itertools
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D)); cols = [c for c in D["C"].columns if c not in excl]
C, O, QV = D["C"][cols], D["O"][cols], D["QV"][cols]; r = C.pct_change(fill_method=None); liq = QV.rolling(30).median() >= 1e6; rl = r.where(liq)
idx = rl.mean(axis=1); T = len(idx); out = []
def pr(s): print(s); out.append(s)
def ac1(x): x = x - x.mean(); d = (x * x).sum(); return (x[1:] * x[:-1]).sum() / d if d > 0 else np.nan
def pe(x, m=4):
    pat = {}; n = 0
    for i in range(len(x) - m + 1):
        p = tuple(np.argsort(x[i:i + m])); pat[p] = pat.get(p, 0) + 1; n += 1
    q = np.array(list(pat.values())) / n; return float(-(q * np.log(q)).sum() / math.log(math.factorial(m)))
pts = list(range(120, T - 21, 20)); S = {k: [] for k in ("S1", "S2", "S3", "S4", "S5")}; Y = {"ret20": [], "vol20": [], "dd20": []}
for t in pts:
    w = idx.iloc[t - 59:t + 1].values
    if np.isnan(w).any(): S1 = np.nan
    S["S1"].append(ac1(w) if not np.isnan(w).any() else np.nan); S["S2"].append(idx.iloc[t - 19:t + 1].std() / idx.iloc[t - 59:t + 1].std())
    sub = rl.iloc[t - 59:t + 1]; sub = sub.loc[:, sub.notna().all()]
    if sub.shape[1] >= 20:
        ev = np.linalg.eigvalsh(np.corrcoef(sub.values.T)); S["S3"].append(ev[-1] / ev.sum())
    else: S["S3"].append(np.nan)
    S["S4"].append(rl.iloc[t - 19:t + 1].std(axis=1).mean()); S["S5"].append(pe(w) if not np.isnan(w).any() else np.nan)
    f = idx.iloc[t + 1:t + 21].values; Y["ret20"].append(np.prod(1 + f) - 1); Y["vol20"].append(f.std()); c = np.cumprod(1 + f); Y["dd20"].append((c / np.maximum.accumulate(c) - 1).min())
S = pd.DataFrame(S); Y = pd.DataFrame(Y); n = len(S); cut = int(0.6 * n)
attendu = {"S1": (-1, 1, -1), "S2": (-1, 1, -1), "S3": (-1, 1, -1), "S4": (1, -1, 1), "S5": (1, -1, 1)}   # signe de rho pour (ret20, vol20, dd20)
NT = 17; seuil = 0.05 / NT; rng = np.random.default_rng(0)
def rho(a, b): m = ~(np.isnan(a) | np.isnan(b)); return pd.Series(a[m]).corr(pd.Series(b[m]), method="spearman") if m.sum() > 10 else np.nan
def pcirc(a, b, obs, sg):
    k = len(a); c = 0
    for s in range(1, k): c += sg * rho(np.roll(a, s), b) >= sg * obs
    return (1 + c) / k
pr(f"données {emp} ; {len(cols)} actifs ; {n} points non chevauchants (découverte {cut}, hors-échantillon {n-cut}) ; seuil Bonferroni {seuil:.4f}\n")
pr("test                              attendu   rho_découv  rho_hors   p_circ_hors   verdict"); surv = []
for s in S.columns:
    for j, y in enumerate(Y.columns):
        sg = attendu[s][j]; a, b = S[s].values, Y[y].values; rd = rho(a[:cut], b[:cut]); rh = rho(a[cut:], b[cut:]); p = pcirc(a[cut:], b[cut:], rh, sg)
        ok = (sg * rd > 0) and (sg * rh > 0) and p < seuil; surv.append(ok)
        pr(f"{s}->{y:6s}                      {'+' if sg>0 else '-'}       {rd:+.3f}     {rh:+.3f}      {p:.3f}       {'SURVIT' if ok else '—'}")
cnt = idx.index; ex = (rl <= -0.08).sum(axis=1).astype(float); a = ex.values[:-1]; b = ex.values[1:]; m = ~(np.isnan(a) | np.isnan(b)); rob = np.corrcoef(a[m], b[m])[0, 1]
c = 0; N = 2000; aa, bb = a[m], b[m]
for _ in range(N): k = int(rng.integers(30, len(aa) - 30)); c += np.corrcoef(np.roll(aa, k), bb)[0, 1] >= rob
p6 = (1 + c) / (1 + N); pr(f"\nS6 contagion (autocorr lag-1 du nombre d'actifs en chute <= -8 %) : r = {rob:+.3f}, p circulaire {p6:.4f}  -> {'SURVIT' if p6 < seuil else '—'}   (a-t-il une cause commune ? voir limites)")
ic = []; wk = list(range(40, T - 8, 7)); mx = rl.rolling(30).max()
for t in wk:
    x = mx.iloc[t]; y = (O.iloc[t + 8] / O.iloc[t + 1] - 1); y = y.where(liq.iloc[t]); m = x.notna() & y.notna()
    if m.sum() >= 30: ic.append((t, x[m].rank().corr(y[m].rank())))
ic = pd.DataFrame(ic, columns=["t", "ic"]); k = int(0.6 * len(ic)); bl = np.arange(len(ic[k:])) // 4
def tb(x): g = pd.Series(x).groupby(np.arange(len(x)) // 4).mean(); return g.mean() / (g.std() / math.sqrt(len(g)))
th = tb(ic.ic[k:].values); ph = 0.5 * math.erfc(abs(th) / math.sqrt(2)) if th < 0 else 1 - 0.5 * math.erfc(abs(th) / math.sqrt(2))
pr(f"S7 loterie (IC rang MAX30 -> rendement 7 j) : découverte {ic.ic[:k].mean():+.4f}, hors-échantillon {ic.ic[k:].mean():+.4f}, t par blocs {th:+.2f}, p(unilatéral, signe -) {0.5*math.erfc(-th/math.sqrt(2)):.4f}  -> {'SURVIT' if (ic.ic[:k].mean()<0 and ic.ic[k:].mean()<0 and 0.5*math.erfc(-th/math.sqrt(2))<seuil) else '—'}")
pr(f"\nSurvivants (hors S6/S7) : {sum(surv)}/15 ; attendus par pur hasard au seuil 0,05 sans correction : {15*0.05:.1f}")
open(sys.argv[2], "w").write("\n".join(out) + "\n")
