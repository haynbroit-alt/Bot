"""LOGIQUE « GRAPHIQUE × HUMAIN » : les figures des graphiques sont-elles la TRACE de comportements humains reproductibles ? (psychologie -> ordres -> prix)
PRÉ-ENREGISTRÉ (3 tests, Bonferroni 0,05/3 = 0,0167 ; découverte 60 % / hors-échantillon 40 % ; unité indépendante = le JOUR, rééchantillonnage par jours) :
H1 RÉSISTANCE sur nombre rond (ancrage/ordres groupés) : l'actif touche par le bas un niveau rond {1,2,5}x10^k (haut >= niveau > clôture veille) et CLÔTURE sous le niveau (rejet) -> rendement net de l'indice du lendemain (-) PLUS négatif qu'avec des niveaux NON ronds (placebo : mêmes niveaux x 1,12 ; 1,37 ; 1,55 ; 1,70).
H2 SUPPORT sur nombre rond : touche par le haut un niveau rond (bas <= niveau < clôture veille) et clôture au-dessus -> rendement du lendemain (+) PLUS positif que placebo.
H3 ANCRAGE sur le plus haut 365 j (George & Hwang) : proximité clôture/plus haut 365 j ; IC de rang hebdo vs rendement 7 j, signe (+) ; puis achat comptant des 20 % les plus proches, net 0,25 %/rotation.
Rendements = excès sur le panier équipondéré du jour. Biais : survivants, un cycle."""
import sys, math
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D)); cols = [c for c in D["C"].columns if c not in excl]
C, O, H, Lw, QV = (D[k][cols] for k in ("C", "O", "H", "L", "QV")); liq = QV.rolling(30).median() >= 1e6; T = len(C)
y = (O.shift(-2) / O.shift(-1) - 1).where(liq); ex = y.sub(y.mean(axis=1), axis=0); out = []
def pr(s): print(s); out.append(s)
Cv, Hv, Lv, Cp, EX, LQ = C.values, H.values, Lw.values, C.shift(1).values, ex.values, liq.values
def niveaux(lo, hi, mult):
    k0, k1 = math.floor(math.log10(lo)), math.floor(math.log10(hi)); out = []
    for k in range(k0 - 1, k1 + 2):
        for m in (1, 2, 5):
            v = m * 10 ** k * mult
            if lo <= v <= hi: out.append(v)
    return out
def evenements(mult):
    res, sup = [], []
    for t in range(2, T - 3):
        for a in range(Cv.shape[1]):
            c, h, l, cp, e = Cv[t, a], Hv[t, a], Lv[t, a], Cp[t, a], EX[t, a]
            if not (LQ[t, a] and c == c and h == h and cp == cp and e == e and l > 0): continue
            for v in niveaux(min(l, cp), max(h, cp), mult / mult):    # niveaux candidats (bruts), ajustés plus bas
                pass
    return res, sup
def collecter(mult):
    R, S = [], []
    n = Cv.shape[1]
    for t in range(2, T - 3):
        for a in range(n):
            c, h, l, cp, e = Cv[t, a], Hv[t, a], Lv[t, a], Cp[t, a], EX[t, a]
            if not (LQ[t, a] and c > 0 and h > 0 and cp > 0 and l > 0 and e == e): continue
            for v in niveaux(min(l, cp) / mult, max(h, cp) / mult, 1.0):
                lv = v * mult
                if cp < lv <= h and c < lv: R.append((t, e))
                if l <= lv < cp and c > lv: S.append((t, e))
    return pd.DataFrame(R, columns=["t", "e"]), pd.DataFrame(S, columns=["t", "e"])
pr(f"données {emp}; {len(cols)} actifs; {T} jours")
rond = collecter(1.0); plac = [collecter(f) for f in (1.12, 1.37, 1.55, 1.70)]
seuil = 0.05 / 3; rng = np.random.default_rng(0); cutj = int(0.6 * T)
def pj(df): return df.groupby("t").e.mean() if len(df) else pd.Series(dtype=float)
def diff(a, b, jours, sg):
    ma = a[a.t.isin(jours)].e.mean(); mb = b[b.t.isin(jours)].e.mean(); return sg * (ma - mb), len(a[a.t.isin(jours)]), len(b[b.t.isin(jours)]), ma, mb
def test(nom, ia, sg):
    P = pd.concat([p[ia] for p in plac]); A = rond[ia]
    jd = set(range(cutj)); jh = set(range(cutj, T))
    dd = diff(A, P, jd, sg); dh = diff(A, P, jh, sg)
    jours = np.array(sorted(set(A[A.t.isin(jh)].t))); ge = P[P.t.isin(jh)].groupby("t").e.agg(["sum", "count"]); ga = A[A.t.isin(jh)].groupby("t").e.agg(["sum", "count"])
    bs = []
    for _ in range(2000):
        sa = rng.choice(ga.index.values, len(ga.index)); sp = rng.choice(ge.index.values, len(ge.index))
        ma = ga.loc[sa, "sum"].sum() / ga.loc[sa, "count"].sum(); mp = ge.loc[sp, "sum"].sum() / ge.loc[sp, "count"].sum(); bs.append(sg * (ma - mp))
    p = (1 + sum(b <= 0 for b in bs)) / 2001
    pr(f"{nom}: événements ronds découverte {dd[1]} / hors-éch. {dh[1]} (placebo {dd[2]} / {dh[2]}) ; excès moyen du lendemain rond {100*dh[3]:+.3f} % vs placebo {100*dh[4]:+.3f} % ; effet attendu (signe) découverte {100*dd[0]:+.3f} %, hors-éch. {100*dh[0]:+.3f} %, p par jours {p:.4f} -> {'SURVIT' if dd[0]>0 and dh[0]>0 and p<seuil else '—'}")
test("H1 résistance sur nombre rond", 0, -1) if False else None
def pick(df): return df
RA, SA = rond; PR = [p[0] for p in plac]; PS = [p[1] for p in plac]
def test2(nom, A, Ps, sg):
    P = pd.concat(Ps); jd = range(cutj); jh = range(cutj, T)
    ad, pdd = A[A.t < cutj].e.mean(), P[P.t < cutj].e.mean(); ah, ph = A[A.t >= cutj], P[P.t >= cutj]
    ga = ah.groupby("t").e.agg(["sum", "count"]); gp = ph.groupby("t").e.agg(["sum", "count"]); bs = []
    for _ in range(2000):
        sa = rng.choice(ga.index.values, len(ga)); sp = rng.choice(gp.index.values, len(gp))
        bs.append(sg * (ga.loc[sa, "sum"].sum() / ga.loc[sa, "count"].sum() - gp.loc[sp, "sum"].sum() / gp.loc[sp, "count"].sum()))
    eff_h = sg * (ah.e.mean() - ph.e.mean()); eff_d = sg * (ad - pdd); p = (1 + sum(b <= 0 for b in bs)) / 2001
    pr(f"{nom}: n ronds découverte {int((A.t<cutj).sum())} / hors-éch. {len(ah)} (placebo {int((P.t<cutj).sum())} / {len(ph)}) ; lendemain rond {100*ah.e.mean():+.3f} % vs placebo {100*ph.e.mean():+.3f} % ; effet (signe attendu) découverte {100*eff_d:+.3f} %, hors-éch. {100*eff_h:+.3f} %, p {p:.4f} -> {'SURVIT' if eff_d>0 and eff_h>0 and p<seuil else '—'}")
test2("H1 résistance sur nombre rond (rejet -> baisse attendue)", RA, PR, -1); test2("H2 support sur nombre rond (rebond -> hausse attendue)", SA, PS, +1)
hi = C.rolling(365, min_periods=200).max(); prox = (C / hi).where(liq); wk = list(range(210, T - 8, 7)); ics = []; rows = []; prev = None; COUT = 0.0025
for t in wk:
    x = prox.iloc[t]; yy = ((O.iloc[t + 8] / O.iloc[t + 1]) - 1).where(liq.iloc[t]); m = x.notna() & yy.notna()
    if m.sum() < 30: continue
    ics.append(x[m].rank().corr(yy[m].rank())); k = max(5, int(0.2 * m.sum())); top = list(x[m].nlargest(k).index); w = pd.Series(1 / k, index=top)
    rot = 1.0 if prev is None else w.reindex(w.index.union(prev.index), fill_value=0).sub(prev.reindex(w.index.union(prev.index), fill_value=0)).abs().sum()
    rows.append(yy[top].mean() - COUT * rot - (yy[m].mean() - COUT * 0.1)); prev = w
ics = np.array(ics); rows = np.array(rows); k = int(0.6 * len(ics))
def tb(a, bl=4): g = pd.Series(a).groupby(np.arange(len(a)) // bl).mean(); return g.mean() / (g.std() / math.sqrt(len(g)))
th = tb(ics[k:]); ph = 0.5 * math.erfc(th / math.sqrt(2)); tr = tb(rows[k:]); prr = 0.5 * math.erfc(tr / math.sqrt(2))
pr(f"H3 ancrage plus haut 365 j : IC découverte {ics[:k].mean():+.4f}, hors-éch. {ics[k:].mean():+.4f} (t {th:+.2f}, p {ph:.4f}) -> {'SURVIT' if ics[:k].mean()>0 and ics[k:].mean()>0 and ph<seuil else '—'} ; achat 20 % plus proches, net : excès {100*rows[k:].mean():+.3f} %/sem (t {tr:+.2f}, p {prr:.4f}), découverte {100*rows[:k].mean():+.3f} %/sem")
open(sys.argv[2], "w").write("\n".join(out) + "\n")
