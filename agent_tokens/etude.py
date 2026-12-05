"""ÉTUDE : trajectoires, surface des fenêtres achat/vente, anomalies, apprentissage automatique, coûts complets. Lecture seule de la base.
Règles absolues codées : coût = frais 1 %/côté + impact S/(liquidité/2) + 0,15 $ fixe par transaction ; position 20 $ ; non négociable si liquidité < 3 x position ;
pool disparu / liquidité < 500 $ = perte totale ; stop contrôlé aux instantanés (le trou entre deux instantanés est SUBI, pas ignoré) ; aucun levier."""
import json, math, os, sqlite3, sys
import numpy as np, pandas as pd
ICI = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(ICI, "donnees", "tokens.db")
SLOTS = [5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 360, 720, 1440]
TAILLE = 20.0; FRAIS = 0.01; FIXE = 0.15; MIN_LIQ_MULT = 3.0; LIQ_MORT = 500.0; MIN_LIQ = 1000.0
JOURNAL = os.path.join(ICI, "journal_essais.jsonl"); ESSAIS_ANTERIEURS = 183   # essais déjà faits sur les mêmes marchés (laboratoire des cryptos liquides)
def cout_cote(S, liq):
    """fraction perdue sur un côté (achat ou vente) : frais + impact du produit constant (quote ~ liq/2), plafonné."""
    return min(0.95, FRAIS + S / (liq / 2.0))
P_PIEGE = 0.32      # part de jetons achetables mais SANS route de revente (calibration Jupiter, liq >= 5000 $, 12/37 ; IC ~18-50 %) : l'achat aveugle les subit, le contrôle de revente avant achat les évite
def ajuster_piege(r_vendable, p=P_PIEGE, controle=False):
    """espérance par achat : sans contrôle de revente, une part p du capital est perdue en totalité ; avec contrôle (devis de revente avant achat), le piège à l'entrée est évité (reste le retrait de liquidité après achat, déjà simulé)."""
    return r_vendable if controle else (1 - p) * r_vendable + p * (-1.0)
def negociable(S, liq): return liq is not None and liq == liq and liq >= max(MIN_LIQ_MULT * S, MIN_LIQ)
def simuler(prix, liq, E, X, stop=None, tp=None, S=TAILLE, ages=None):
    """prix/liq : dict {slot: valeur|None} ; créneau ABSENT du dict = non observé (pool trop jeune ou instantané raté) -> pas de perte inventée ; créneau PRÉSENT avec prix vide = pool disparu = perte totale.
    Retourne le rendement NET sur S, ou None (entrée/sortie non observée, non négociable, ou ordre des instants incohérent). Achat au créneau E, sortie au créneau X (ou stop/objectif sur un instantané)."""
    if E not in prix or X not in prix: return None
    pE, lE = prix.get(E), liq.get(E)
    if pE is None or pE != pE or pE <= 0 or not negociable(S, lE): return None
    if ages and E in ages and X in ages and ages[X] - ages[E] < 0.5 * (X - E): return None      # fenêtres de tolérance qui se chevauchent
    jetons = S * (1 - cout_cote(S, lE)) / pE; frais_fixes = 2 * FIXE
    for s in [x for x in SLOTS if E < x <= X]:
        if s not in prix: continue                                    # non observé : aucun contrôle de stop possible (le trou sera subi au créneau suivant)
        p, l = prix.get(s), liq.get(s)
        if p is None or p != p or p <= 0 or l is None or l != l or l < LIQ_MORT: return -1.0   # mort / retrait de liquidité
        v = jetons * p
        if s == X or (stop is not None and v <= S * (1 - stop)) or (tp is not None and v >= S * (1 + tp)):
            out = v * (1 - cout_cote(v, l)) - frais_fixes
            return out / S - 1
    return None
def journaliser(entree):
    open(JOURNAL, "a").write(json.dumps(entree) + "\n")
def essais_total():
    n = sum(1 for _ in open(JOURNAL)) if os.path.exists(JOURNAL) else 0
    return n + ESSAIS_ANTERIEURS
def charger(chemin=DB):
    c = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
    P = pd.read_sql("SELECT * FROM pools", c); N = pd.read_sql("SELECT * FROM snaps", c); J = pd.read_sql("SELECT * FROM jup", c)
    return P, N, J
def chemins(N):
    prix, liq, ages = {}, {}, {}
    for r in N.itertuples(index=False):
        prix.setdefault(r.pool, {})[r.slot] = (None if r.prix is None or r.prix != r.prix else r.prix)
        liq.setdefault(r.pool, {})[r.slot] = (None if r.liq is None or r.liq != r.liq else r.liq)
        ages.setdefault(r.pool, {})[r.slot] = r.age
    return prix, liq, ages
def eligibles(P, X, maintenant=None):
    """pools (1 seul par token : premier créé) dont TOUS les créneaux <= X sont échus (âge >= 1,5 X + 3 min) : pas de censure à droite."""
    import time
    t = maintenant or time.time(); P = P.sort_values("cree").drop_duplicates("token")
    return list(P[P.cree <= t - (1.5 * X + 3) * 60]["pool"])
def surface(P, prix, liq, ages, Es=(5, 10, 15, 20, 30, 45, 60), stops=(None, 0.2, 0.35, 0.5)):
    """rendement net MOYEN en achetant TOUT token négociable à l'âge E et en vendant à X, par stop. CHAQUE case essayée est journalisée (même si n<30) : elle compte pour Bonferroni."""
    lignes = []
    for E in Es:
        for X in [s for s in SLOTS if s > E]:
            ids = eligibles(P, X)
            for st in stops:
                r = np.array([x for x in (simuler(prix.get(p, {}), liq.get(p, {}), E, X, st, ages=ages.get(p)) for p in ids) if x is not None])
                journaliser(dict(E=E, X=X, stop=st, n=int(len(r)), n_eligibles=len(ids)))
                if len(r) < 30: continue
                rng = np.random.default_rng(1); bs = [rng.choice(r, len(r)).mean() for _ in range(1500)]
                lignes.append(dict(E=E, X=X, stop=st, n=len(r), n_eligibles=len(ids), moy=float(r.mean()), med=float(np.median(r)), ic_lo=float(np.percentile(bs, 2.5)), ic_hi=float(np.percentile(bs, 97.5)),
                                   part_perte_totale=float(np.mean(r <= -0.999)), part_gain=float(np.mean(r > 0)), sans_meilleur=float(np.sort(r)[:-1].mean())))
    return lignes
def jup_features(J):
    out = {}
    for r in J.itertuples(index=False):
        d = json.loads(r.j) if r.j else None
        if not d: out[r.token] = dict(jup_connu=0); continue
        a = d.get("audit") or {}
        out[r.token] = dict(jup_connu=1, top_holders=a.get("topHoldersPercentage"), dev_pct=a.get("devBalancePercentage"), mint_off=1 if a.get("mintAuthorityDisabled") else 0,
                            freeze_off=1 if a.get("freezeAuthorityDisabled") else 0, organique=d.get("organicScore"), nb_detenteurs=d.get("holderCount"), pump=1 if (d.get("launchpad") or "").lower().startswith("pump") else 0)
    return out
def caracteristiques(P, N, J, E=10):
    """AUDIT JUPITER : n'est utilisé que si l'audit a été pris AVANT l'instantané E (jup.ts <= ts(E)) ; sinon les champs Jupiter sont vides (NaN) : pas de regard dans le futur."""
    """features connues AU créneau E (aucun créneau > E n'est lu : pas de regard dans le futur)."""
    jf = jup_features(J); jts = dict(zip(J.token, J.ts)); S = N[N.slot <= E].sort_values(["pool", "slot"]); rows = []
    for pool, g in S.groupby("pool"):
        e = g[g.slot == E]
        if e.empty or e.iloc[0].prix is None or e.iloc[0].prix != e.iloc[0].prix: continue
        e = e.iloc[0]; g0 = g[g.slot == 0]; p0 = g0.iloc[0].prix if not g0.empty else np.nan
        tok = P.loc[P.pool == pool, "token"].iloc[0]; d = jf.get(tok, dict(jup_connu=0))
        if tok not in jts or jts[tok] > e.ts: d = dict(jup_connu=np.nan)
        achat = 0 if pd.isna(e.buys1h) else e.buys1h; vente = 0 if pd.isna(e.sells1h) else e.sells1h
        rows.append(dict(pool=pool, liq=e.liq, fdv=e.fdv, log_liq=math.log1p(e.liq or 0), log_fdv=math.log1p(e.fdv or 0), desequilibre=(achat - vente) / max(1, achat + vente),
                         traders=e.utr1h or 0, vol_sur_liq=(e.vol1h or 0) / max(1.0, e.liq or 1.0), pc5=e.pc5, pc1h=e.pc1h, depuis_creation=(e.prix / p0 - 1) if p0 == p0 and p0 else np.nan,
                         acheteurs_vendeurs=(e.buyers1h or 0) / max(1, (e.sellers1h or 0)), **{k: d.get(k) for k in ("jup_connu", "top_holders", "dev_pct", "mint_off", "freeze_off", "organique", "nb_detenteurs", "pump")}))
    return pd.DataFrame(rows).set_index("pool")
