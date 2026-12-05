"""LE LANGAGE HUMAIN COMME DONNÉE : titres Hacker News sur le crypto (2017-2026) -> variables mathématiques quotidiennes -> relation avec les marchés.
Variables (fixées avant lecture) : attention (log nb d'histoires), engagement (log points+commentaires), peur / avidité / incertitude (parts de titres contenant un lexique fixe, lissées sur 3 jours),
répétition (similarité de Jaccard moyenne entre titres : écho), nouveauté (part de mots jamais vus dans les 60 j précédents : émergence), silence (attention sous le 10e centile 90 j), indice Peur/Avidité (FNG),
+ 3 produits (attention x peur, nouveauté x attention, répétition x peur). Toutes en écarts normalisés par le passé (z sur 90 j glissants : aucun regard dans le futur).
Cibles : rendement ouverture->ouverture du jour t+1 (ret1), sur 3 jours (ret3), amplitude du jour t+1 (vol1). 33 tests sur BTC, réplication sur ETH ; découverte 60 % / holdout 40 % ; Bonferroni ;
TÉMOIN : décalage circulaire de toutes les variables (>= 60 j), p familial = part des décalages dont le |t| maximal sur les 33 tests dépasse celui observé. Test de prédiction de volatilité : ajout au modèle HAR (hors échantillon)."""
import json, re, sys, math, datetime
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
FEAR = set("crash collapse scam hack hacked ban banned bubble ponzi fraud theft stolen fear plunge dump bankrupt bankruptcy lawsuit arrest crackdown rug exploit panic dead worthless warning risk".split())
GREED = set("moon rally surge soar soars record adoption etf bullish breakout boom gains rise rises bull wealth millionaire buy invest approved approval institutional".split())
INCERT = set("maybe could might unclear uncertain whether should why".split())
STOP = set("the and for with from that this are was you your have has not but all can how what why who when will its into out new more than about one use using over".split())
tok = lambda s: set(w for w in re.findall(r"[a-z]{3,}", s.lower()) if w not in STOP)
hn = json.load(open(sys.argv[1])); fng = json.load(open(sys.argv[2]))["data"]
rows = [(datetime.datetime.fromtimestamp(v[0], datetime.UTC).date(), v[1], v[2], v[3]) for v in hn.values()]
df = pd.DataFrame(rows, columns=["jour", "titre", "pts", "com"]); df["jour"] = pd.to_datetime(df["jour"]); days = pd.date_range("2017-08-17", "2026-12-04")
g = {d: x for d, x in df.groupby("jour")}; vus = {}; hist = []   # mots vus
N = pd.Series(0.0, index=days); ENG = N.copy(); PEUR = N.copy(); AVID = N.copy(); INC = N.copy(); REP = pd.Series(np.nan, index=days); NOUV = REP.copy(); nf = N.copy(); na = N.copy(); ni = N.copy()
from collections import deque; fenetre = deque()
for d in days:
    x = g.get(d)
    while fenetre and (d - fenetre[0][0]).days > 60: fenetre.popleft()
    connus = set().union(*[w for _, w in fenetre]) if fenetre else set()
    if x is not None:
        T = [tok(t) for t in x["titre"]]; N[d] = len(x); ENG[d] = x["pts"].sum() + x["com"].sum()
        nf[d] = sum(1 for t in T if t & FEAR); na[d] = sum(1 for t in T if t & GREED); ni[d] = sum(1 for t, s in zip(T, x["titre"]) if (t & INCERT) or "?" in s)
        mots = set().union(*T) if T else set()
        if mots and len(connus) > 200: NOUV[d] = len(mots - connus) / len(mots)
        S = T[:30]
        if len(S) >= 3: REP[d] = np.mean([len(a & b) / max(1, len(a | b)) for i, a in enumerate(S) for b in S[i + 1:]])
        fenetre.append((d, mots))
r3 = lambda s: s.rolling(3, min_periods=1).sum()
n3 = r3(N); peur = r3(nf) / n3.replace(0, np.nan); avid = r3(na) / n3.replace(0, np.nan); inc = r3(ni) / n3.replace(0, np.nan)
att = np.log1p(N); eng = np.log1p(ENG); rep = REP.rolling(3, min_periods=1).mean(); nouv = NOUV.rolling(3, min_periods=1).mean()
silence = (att < att.rolling(90).quantile(0.10).shift(1)).astype(float)
F = pd.Series({pd.Timestamp(datetime.datetime.fromtimestamp(int(x["timestamp"]), datetime.UTC).date()): float(x["value"]) for x in fng}).reindex(days).interpolate(limit=3)
z = lambda s: (s - s.rolling(90, min_periods=60).mean().shift(1)) / s.rolling(90, min_periods=60).std().shift(1)
V = pd.DataFrame(dict(attention=z(att), engagement=z(eng), peur=z(peur), avidite=z(avid), incertitude=z(inc), repetition=z(rep), nouveaute=z(nouv), silence=silence, fng=z(F), fng_niveau=(F - 50) / 25), index=days)
V["attention_x_peur"] = V.attention * V.peur; V["nouveaute_x_attention"] = V.nouveaute * V.attention; V["repetition_x_peur"] = V.repetition * V.peur
D, emp, d0 = L.charger(sys.argv[3]); idx = pd.to_datetime([pd.Timestamp("1970-01-01") + pd.Timedelta(days=d0 + i) for i in range(len(D["C"]))])
def cibles(sym):
    O = pd.Series(D["O"][sym].values, index=idx); Hh = pd.Series(D["H"][sym].values, index=idx); Lw = pd.Series(D["L"][sym].values, index=idx); C = pd.Series(D["C"][sym].values, index=idx)
    T = pd.DataFrame(dict(ret1=O.shift(-2) / O.shift(-1) - 1, ret3=O.shift(-4) / O.shift(-1) - 1, vol1=np.log(((Hh - Lw) / C).shift(-1))), index=idx); return T, np.log((Hh - Lw) / C)
def tests(V, T, a, b, h_by={"ret1": 1, "ret3": 3, "vol1": 1}):
    out = {}
    for c in T.columns:
        for v in V.columns:
            x = V[v].iloc[a:b]; y = T[c].iloc[a:b]; m = x.notna() & y.notna(); xs, ys = x[m].iloc[::h_by[c]], y[m].iloc[::h_by[c]]
            if len(xs) < 60 or xs.std() == 0: out[(v, c)] = (0.0, 0.0, 1.0, len(xs)); continue
            ic = xs.rank().corr(ys.rank()); n = len(xs); t = ic * math.sqrt((n - 2) / max(1e-9, 1 - ic ** 2)); out[(v, c)] = (float(ic), float(t), 2 * L.phi_sf(abs(t)), n)
    return out
res = {}
for sym in ("BTCUSDT", "ETHUSDT"):
    T, lv = cibles(sym); n = len(T); first = int(np.where(V.attention.reindex(idx).notna().values)[0][0]) + 5; cut = int(first + 0.6 * (n - first))
    Vr = V.reindex(idx)
    disc = tests(Vr, T, first, cut - 5); ho = tests(Vr, T, cut, n - 5); res[sym] = (disc, ho, Vr, T, lv, first, cut, n)
disc, ho, Vr, T, lv, first, cut, n = res["BTCUSDT"]; disc_e, ho_e = res["ETHUSDT"][0], res["ETHUSDT"][1]
NT = len(disc); seuil = 0.05 / NT
print(f"BTC : {n} jours, découverte jusqu'à l'index {cut} ; {NT} tests ; Bonferroni {seuil:.4f}")
gagnants = [k for k in disc if disc[k][2] < seuil]
print(f"gagnants en découverte (p < {seuil:.4f}) : {len(gagnants)}")
for k in sorted(disc, key=lambda k: disc[k][2])[:8]:
    ok = k in gagnants; s = np.sign(disc[k][0]); rep_btc = ho[k][2] < 0.05 / max(1, len(gagnants)) and np.sign(ho[k][0]) == s; rep_eth = ho_e[k][2] < 0.05 and np.sign(ho_e[k][0]) == s
    print(f"  {k[0]:22s} -> {k[1]}: découverte IC {disc[k][0]:+.3f} (p {disc[k][2]:.1e}) | holdout BTC IC {ho[k][0]:+.3f} (p {ho[k][2]:.3f}) | holdout ETH IC {ho_e[k][0]:+.3f} (p {ho_e[k][2]:.3f}) {'-> RÉPLIQUÉ (BTC+ETH)' if ok and rep_btc and rep_eth else ''}")
# témoin : décalage circulaire de toutes les variables
rng = np.random.default_rng(4); tmax_obs = max(abs(ho[k][1]) for k in ho); sup = 0; R = 300
for _ in range(R):
    off = int(rng.integers(60, n - 60)); Vs = Vr.copy(); Vs[:] = np.roll(Vr.values, off, axis=0); h2 = tests(Vs, T, cut, n - 5); sup += max(abs(v[1]) for v in h2.values()) >= tmax_obs
print(f"\nTÉMOIN (décalage circulaire, {R} tirages) : |t| max observé en holdout BTC = {tmax_obs:.2f} ; p familial = {(1 + sup) / (1 + R):.3f}")
# volatilité : variables de langage ajoutées au modèle HAR, hors échantillon
for sym in ("BTCUSDT", "ETHUSDT"):
    _, _, Vr_, T_, lv_, first_, cut_, n_ = res[sym]; y = T_["vol1"]
    X0 = pd.DataFrame(dict(c=1.0, v1=lv_, v5=lv_.rolling(5).mean(), v22=lv_.rolling(22).mean()), index=T_.index)
    lang = ["attention", "engagement", "peur", "avidite", "incertitude", "repetition", "nouveaute", "silence", "fng"]; X1 = pd.concat([X0, Vr_[lang].fillna(0.0)], axis=1)
    def mse(X):
        a = X.iloc[first_:cut_ - 5]; ya = y.iloc[first_:cut_ - 5]; m = a.notna().all(axis=1) & ya.notna(); beta = np.linalg.lstsq(a[m].values, ya[m].values, rcond=None)[0]
        b = X.iloc[cut_:n_ - 5]; yb = y.iloc[cut_:n_ - 5]; mb = b.notna().all(axis=1) & yb.notna(); e = yb[mb].values - b[mb].values @ beta; return e ** 2
    e0, e1 = mse(X0), mse(X1); d = e0 - e1; nb = len(d) // 10; bl = d[:nb * 10].reshape(nb, 10).mean(1); r = np.random.default_rng(1); bs = [r.choice(bl, nb).mean() for _ in range(4000)]
    print(f"VOLATILITÉ {sym[:3]} (hors échantillon, n={len(d)}) : MSE HAR {e0.mean():.4f} -> HAR + langage {e1.mean():.4f}  ({(1 - e1.mean() / e0.mean()):+.2%}) ; IC95 du gain [{np.percentile(bs, 2.5):+.4f};{np.percentile(bs, 97.5):+.4f}]")
