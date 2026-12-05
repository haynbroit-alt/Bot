"""PRÉ-ENREGISTREMENT et test en PAPIER (aucun argent) de la piste min30 : règle gelée le 2026-12-05, évaluée uniquement sur des jours POSTÉRIEURS.
Règle H6 : chaque 7 jours, à la clôture du dernier jour complet, acheter à l'ouverture suivante, à parts égales, le tiers de l'univers (>= 1 M$/jour, >= 120 j d'historique)
ayant le pire jour sur 30 j le moins mauvais (min30 le plus haut) ; revendre 7 jours après ; comparer au panier équipondéré de l'univers ; coût 0,25 %/unité échangée.
Verdict futur : H6 confirmée si l'excès net cumulé sur >= 26 périodes (6 mois) a un IC95 > 0 ; sinon réfutée. Aucun réglage entre-temps.
Usage : papier.py decider entrepot.npz | papier.py evaluer entrepot.npz"""
import sys, json, os, datetime
import numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import labo as L
REG = os.path.join(os.path.dirname(__file__), "registre_papier.jsonl")
def prep(chemin):
    D, emp, d0 = L.charger(chemin); today = (datetime.datetime.now(datetime.UTC).date() - datetime.date(1970, 1, 1)).days
    if d0 + len(D["C"]) - 1 >= today:   # dernier jour incomplet : on le retire
        D = {k: v.iloc[:-1] for k, v in D.items()}
    return D, emp, d0
def decider(chemin):
    D, emp, d0 = prep(chemin); U = L.masque(D); S = L.signaux(D); t = len(D["C"]) - 1; row = S["min30"].iloc[t].where(U.iloc[t]).dropna()
    k = max(3, len(row) // 3); sel = list(row.nlargest(k).index); jour = (datetime.date(1970, 1, 1) + datetime.timedelta(days=d0 + t)).isoformat()
    e = dict(jour_signal=jour, achat="ouverture du jour suivant", sortie_jours=7, titres=sel, panier=list(row.index), empreinte_donnees=emp)
    open(REG, "a").write(json.dumps(e) + "\n"); print(jour, "sélection", len(sel), "sur", len(row), sel[:10])
def evaluer(chemin):
    D, emp, d0 = prep(chemin); rows = [json.loads(x) for x in open(REG)]; ex = []
    for e in rows:
        t = (datetime.date.fromisoformat(e["jour_signal"]) - datetime.date(1970, 1, 1)).days - d0
        if t + 8 >= len(D["O"]): continue
        r = (D["O"].iloc[t + 8] / D["O"].iloc[t + 1] - 1).fillna(0.0)
        g = r[e["titres"]].mean(); b = r[e["panier"]].mean()
        ex.append((e["jour_signal"], float(g - b - 2 * L.COUT)))   # coût pessimiste : aller-retour complet de la stratégie, panier gratuit
    print(f"{len(ex)} périodes évaluées sur {len(rows)} décisions"); [print(" ", d, f"{x:+.3%}") for d, x in ex]
    if len(ex) >= 26:
        v = np.array([x for _, x in ex]); b = v[:len(v)//4*4].reshape(-1, 4).mean(1); rng = np.random.default_rng(1)
        bs = [rng.choice(b, len(b)).mean() * 52 for _ in range(4000)]; print("excès net annualisé", v.mean() * 52, "IC95", np.percentile(bs, [2.5, 97.5]))
if __name__ == "__main__": (decider if sys.argv[1] == "decider" else evaluer)(sys.argv[2])
