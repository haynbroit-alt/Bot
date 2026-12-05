"""LE NOM COMME COMMANDE : le nom d'un jeton neuf est une phrase lancée à la foule. Sa langue prédit-elle survie et rendement ?
Variables du nom (fixées avant lecture) : longueur, emoji/non-ASCII, tout en majuscules, chiffres, familles lexicales (animal, politique/célébrité, IA/tech, argent, culte/mème "inu/pepe/doge/wif"), mot « the », ET COPIE : nombre d'autres pools portant le même nom normalisé créés dans les 24 h précédentes (écho/clone).
Résultats (par pool) : survie = prix et liquidité >= 500 $ présents à 60 min ; rendement brut 10->60 min (winsorisé 5 %-95 %) pour les pools à liquidité >= 1 000 $ à 10 min. Test par permutation (5 000), 30 tests -> Bonferroni 0,05/30.
Les pools créés AVANT le gel (gel_noms.json) = exploratoire ; confirmation SEULEMENT sur les pools créés APRÈS le gel. Usage : noms_tokens.py [gel]"""
import json, os, re, sqlite3, sys, time, math
import numpy as np, pandas as pd
DB = "agent_tokens/donnees/tokens.db"; GEL = "lab/langage/gel_noms.json"
FAM = {"animal": r"\b(dog|doge|cat|inu|frog|pepe|shib|monkey|ape|bear|bull|wolf|bird|fish|duck|hamster|pig|cow|lion|tiger|panda|rabbit|bunny|penguin)\b",
       "politique": r"\b(trump|biden|maga|elon|musk|putin|obama|kamala|harris|vance|president|donald|melania|vote|election)\b", "ia_tech": r"\b(ai|gpt|agent|bot|robot|neural|quantum|cyber|tech|llm|claude|grok|deepseek)\b",
       "argent": r"\b(coin|cash|gold|money|rich|million|billion|moon|pump|gem|profit|bank|dollar|usd)\b", "culte": r"\b(inu|pepe|wif|bonk|chad|based|wojak|giga|sigma|skibidi)\b"}
def norm(s): return re.sub(r"[^a-z0-9]", "", re.sub(r"\s*/\s*sol\s*$", "", s.lower()))
def features(P):
    P = P.sort_values("cree").copy(); P["base"] = [re.sub(r"\s*/\s*SOL\s*$", "", n, flags=re.I) for n in P["nom"]]; P["nn"] = P["base"].map(norm)
    X = pd.DataFrame(index=P.index); low = P["base"].str.lower()
    X["long_gt10"] = P["base"].str.len() > 10; X["non_ascii"] = P["base"].map(lambda s: any(ord(c) > 127 for c in s)); X["majuscules"] = P["base"].map(lambda s: s.isupper() and len(s) > 1)
    X["chiffres"] = P["base"].str.contains(r"\d"); X["the"] = low.str.contains(r"\bthe\b")
    for k, rx in FAM.items(): X[k] = low.str.contains(rx, regex=True)
    cop = []; vus = {}
    for i, r in P.iterrows():
        l = [t for t in vus.get(r.nn, []) if r.cree - t <= 86400 and t < r.cree]; cop.append(len(l)); vus.setdefault(r.nn, []).append(r.cree)
    X["clone_1plus"] = np.array(cop) >= 1; X["clone_3plus"] = np.array(cop) >= 3; return X.astype(bool), P
def resultats(P, N):
    d = {}
    for r in N.itertuples(index=False): d.setdefault(r.pool, {})[r.slot] = (r.prix, r.liq)
    surv, ret = {}, {}
    for pool, s in d.items():
        if 60 in s: p, l = s[60]; surv[pool] = float(p is not None and p == p and l is not None and l == l and l >= 500)
        if 10 in s and 60 in s and s[10][0] and s[10][1] and s[10][1] >= 1000 and s[60][0] and s[60][0] == s[60][0]: ret[pool] = s[60][0] / s[10][0] - 1
        elif 10 in s and 60 in s and s[10][1] and s[10][1] >= 1000: ret[pool] = -1.0
    return pd.Series(surv), pd.Series(ret)
def perm(x, y, rng, B=5000):
    m = x.astype(bool).values; n1 = m.sum()
    if n1 < 8 or (len(m) - n1) < 8: return None
    obs = y[m].mean() - y[~m].mean(); sup = 0
    for _ in range(B): q = rng.permutation(m); sup += abs(y[q].mean() - y[~q].mean()) >= abs(obs)
    return obs, (1 + sup) / (B + 1), int(n1)
if __name__ == "__main__":
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); P = pd.read_sql("SELECT * FROM pools", c).drop_duplicates("token"); N = pd.read_sql("SELECT pool,slot,prix,liq FROM snaps WHERE slot IN (10,60)", c)
    if len(sys.argv) > 1 and sys.argv[1] == "gel":
        json.dump(dict(gel_ts=time.time(), regle="features du nom (voir noms_tokens.py) ; confirmation sur pools créés après gel_ts ; Bonferroni 0,05/30"), open(GEL, "w")); print("gelé"); sys.exit()
    gel = json.load(open(GEL))["gel_ts"] if os.path.exists(GEL) else None
    X, P2 = features(P); surv, ret = resultats(P2, N); rng = np.random.default_rng(3)
    for nom, cond in (("EXPLORATOIRE (créés avant le gel)", (P2.cree < gel) if gel else P2.cree < 0), ("CONFIRMATOIRE (créés après le gel)", (P2.cree >= gel) if gel else P2.cree > 1e18)):
        ids = set(P2.index[cond]); pools = P2.loc[list(ids), "pool"]
        for cible, S in (("survie à 60 min", surv), ("rendement 10->60 (négociables)", ret.clip(ret.quantile(0.05), ret.quantile(0.95)))):
            S2 = S[[p for p in S.index if p in set(pools)]]; Xs = X.loc[[i for i in ids if P2.loc[i, "pool"] in S2.index]]; Xs.index = P2.loc[Xs.index, "pool"]; Xs = Xs.loc[S2.index.intersection(Xs.index)]; y = S2.loc[Xs.index].values
            print(f"\n{nom} — {cible} : n={len(y)}, moyenne {y.mean() if len(y) else float('nan'):+.3f}")
            for f in X.columns:
                r = perm(Xs[f], y, rng, 3000) if len(y) >= 40 else None
                if r: print(f"   {f:12s} n_groupe={r[2]:4d}  écart de moyenne {r[0]:+.3f}  p={r[1]:.4f} {'*' if r[1] < 0.05 / 30 else ''}")
