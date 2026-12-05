"""ATTAQUE DU RÉSULTAT « RÉGIMES » comme s'il était faux. Pré-enregistré : 12 variantes (MA 30/50/100/200 x fenêtre vol 10/20/40), AUCUNE retirée après lecture.
Validation en AVANT-GLISSANT (walk-forward) : à chaque année civile, le choix par régime n'utilise QUE les jours antérieurs (min 500 j) ; on évalue l'année suivante.
Mesures : (a) méta vs meilleure unique (même info, mêmes années) ; (b) mécanisme : le méta bat-il la règle simple « momentum seulement si tendance haussière » ? ;
(c) univers réduit BTC+ETH+BNB+SOL+XRP (jamais sortis du top : moins de biais de survie). Bonferroni 0,05/12 sur la part d'années gagnantes (test des signes)."""
import sys, math, itertools
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D))
C0, O0, QV0 = D["C"], D["O"], D["QV"]; cols = [c for c in C0.columns if c not in excl]
COUT = 0.0025; STR = ["TOUJOURS", "TENDANCE", "MOMENTUM", "REBOND", "CASH"]
dates = pd.to_datetime((np.arange(len(C0)) + d0) * 86400, unit="s"); annee = pd.Series(dates.year, index=C0.index)
def monter(colonnes, ma, vw):
    C, O, QV = C0[colonnes], O0[colonnes], QV0[colonnes]
    y = O.shift(-2) / O.shift(-1) - 1; r = C.pct_change(fill_method=None); liq = QV.rolling(30).median() >= 1e6; ok = liq & C.notna() & y.notna(); yy = y.where(ok).fillna(0)
    idx = r.where(liq).mean(axis=1).fillna(0); IDX = (1 + idx).cumprod(); mm = IDX.rolling(ma).mean(); tend = IDX > mm
    vol = idx.rolling(vw).std(); volh = vol > vol.expanding(100).median(); reg = (tend.astype(int) * 2 + volh.astype(int)).where(vol.notna() & mm.notna())
    def eg(m): m = m & ok; n = m.sum(axis=1).replace(0, np.nan); return m.div(n, axis=0).fillna(0)
    W = {"TOUJOURS": eg(ok)}; W["TENDANCE"] = W["TOUJOURS"].mul(tend.astype(float), axis=0)
    W["MOMENTUM"] = eg(C.pct_change(20, fill_method=None).where(ok).rank(axis=1, pct=True) >= 0.8); W["REBOND"] = eg(C.pct_change(5, fill_method=None).where(ok).rank(axis=1, pct=True) <= 0.2); W["CASH"] = W["TOUJOURS"] * 0
    net = lambda w: (w * yy).sum(axis=1) - COUT * w.diff().abs().sum(axis=1).fillna(0)
    R = pd.DataFrame({k: net(w) for k, w in W.items()}); R["MOM_SI_TENDANCE"] = net(W["MOMENTUM"].mul(tend.astype(float), axis=0))
    v = reg.notna() & (np.arange(len(R)) < len(R) - 2); return R[v], reg[v].astype(int)
def walk(R, reg):
    res = []
    for a in sorted(annee[R.index].unique()):
        te = R.index[annee[R.index] == a]; tr = R.index[R.index < te[0]]
        if len(tr) < 500 or len(te) < 100: continue
        ch = {g: R.loc[tr[reg[tr] == g], STR].mean().idxmax() if (reg[tr] == g).any() else "CASH" for g in range(4)}
        uni = R.loc[tr, STR].drop(columns="CASH").mean().idxmax()
        m = np.mean([R.loc[t, ch[reg[t]]] for t in te]); res.append((a, m, R.loc[te, uni].mean(), R.loc[te, "MOM_SI_TENDANCE"].mean(), R.loc[te, "TOUJOURS"].mean()))
    return pd.DataFrame(res, columns=["annee", "meta", "unique", "mom_si_tend", "toujours"]).set_index("annee")
def sign_p(k, n): return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n
out = []; pr = lambda s: (print(s), out.append(s))
pr(f"données {emp} ; {len(cols)} actifs ; walk-forward annuel, coût {COUT*100:.2f} %/rotation")
bilan = []
for ma, vw in itertools.product((30, 50, 100, 200), (10, 20, 40)):
    R, reg = monter(cols, ma, vw); W = walk(R, reg); g = int((W.meta > W.unique).sum()); n = len(W); g2 = int((W.meta > W.mom_si_tend).sum())
    bilan.append((ma, vw, n, g, sign_p(g, n), g2, 365 * W.meta.mean() * 100, 365 * W.unique.mean() * 100, 365 * W.mom_si_tend.mean() * 100))
    pr(f"MA{ma:3d} vol{vw:2d}: années {n}  méta>unique {g}/{n} (p={sign_p(g,n):.3f})  méta>règle-simple {g2}/{n}   rend./an  méta {bilan[-1][6]:+6.1f}  unique {bilan[-1][7]:+6.1f}  mom-si-tendance {bilan[-1][8]:+6.1f}")
b = np.array([(x[3] / x[2]) for x in bilan]); b2 = np.array([(x[5] / x[2]) for x in bilan])
pr(f"\nPart moyenne d'années où le méta bat la meilleure unique : {100*b.mean():.0f} % ; bat la règle simple « momentum si tendance haussière » : {100*b2.mean():.0f} %")
pr(f"Variantes avec p<0,05/12 (méta>unique) : {sum(x[4] < 0.05/12 for x in bilan)}/12 ; rendement moyen annuel méta {np.mean([x[6] for x in bilan]):+.1f} % vs unique {np.mean([x[7] for x in bilan]):+.1f} % vs règle simple {np.mean([x[8] for x in bilan]):+.1f} %")
gros = [c for c in ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"] if c in cols]
R, reg = monter(gros, 50, 20); W = walk(R, reg)
pr(f"\nUnivers réduit {gros} (MA50/vol20) : méta>unique {(W.meta>W.unique).sum()}/{len(W)} ; rend./an méta {365*W.meta.mean()*100:+.1f} % unique {365*W.unique.mean()*100:+.1f} % toujours {365*W.toujours.mean()*100:+.1f} %")
pr(W.mul(365 * 100).round(1).to_string())
open(sys.argv[2], "w").write("\n".join(out) + "\n")
