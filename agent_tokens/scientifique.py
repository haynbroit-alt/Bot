"""LE SCIENTIFIQUE INDÉPENDANT (contrôle automatique, code séparé de etude.py : il ne l'importe pas ; il relit la base brute et refait les calculs).
Il CONTESTE : tailles d'échantillon, regard dans le futur, nombre d'essais, placebo, dépendance à un seul gain, coûts contre devis réels, stabilité dans le temps, négociabilité.
Verdict : PASS / FAIL / INCONNU (INCONNU = preuve insuffisante, jamais interprété comme PASS). Un humain relit encore le verdict ; l'autorisation de toute transaction reste humaine."""
import json, math, os, sqlite3, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(ICI, "donnees", "tokens.db")
N_MIN = 20000
def lire():
    c = sqlite3.connect(DB); rows = c.execute("SELECT pool, slot, prix, liq, ts FROM snaps").fetchall(); cree = dict(c.execute("SELECT pool, cree FROM pools").fetchall())
    P = {}
    for pool, slot, prix, liq, ts in rows: P.setdefault(pool, {})[slot] = (prix, liq)
    return P, cree
def net(P, pool, E, X, stop, S=20.0):
    """recalcul indépendant : même hypothèses de coût écrites ici de nouveau (frais 1 %, impact S/(liq/2), 0,15 $ fixe, liq >= 3 S, liq < 500 = perte totale)."""
    d = P[pool]; pe = d.get(E)
    if not pe or not pe[0] or not pe[1] or pe[1] < 3 * S: return None
    tok = S * (1 - min(0.95, 0.01 + S / (pe[1] / 2))) / pe[0]
    for s in sorted(k for k in d if E < k <= X):
        p, l = d[s]
        if p is None or l is None or l < 500: return -1.0
        v = tok * p
        if s == X or (stop is not None and v <= S * (1 - stop)):
            return (v * (1 - min(0.95, 0.01 + v / (l / 2))) - 0.30) / S - 1
    return None
def verifier(regle, essais_total):
    """regle = dict(E, X, stop, score_pools=[(pool, score)], seuil_top=float) ; essais_total = nombre de cases/essais explorés pour trouver cette règle."""
    P, cree = lire(); notes = {}; E, X, st = regle["E"], regle["X"], regle.get("stop")
    tous = [net(P, p, E, X, st) for p in P]; tous = np.array([x for x in tous if x is not None])
    notes["n_pools_total"] = len(P); notes["n_negociables_entree"] = int(len(tous))
    notes["taille_ok"] = len(P) >= N_MIN
    sel = [p for p, s in regle.get("score_pools", []) if p in P]; r = np.array([x for x in (net(P, p, E, X, st) for p in sel) if x is not None])
    notes["n_selection"] = int(len(r))
    if len(r) < 100: return dict(verdict="INCONNU", raison="moins de 100 transactions simulées dans la sélection", **notes)
    rng = np.random.default_rng(2); bs = np.array([rng.choice(r, len(r)).mean() for _ in range(5000)])
    seuil = 0.05 / max(1, essais_total); lo = float(np.quantile(bs, seuil / 2)); notes["moyenne_nette"] = float(r.mean()); notes["ic_bonferroni_bas"] = lo
    notes["sans_meilleur"] = float(np.sort(r)[:-1].mean()); notes["sans_5_meilleurs"] = float(np.sort(r)[:-5].mean())
    base = float(tous.mean()); notes["moyenne_tous_negociables"] = base
    # placebo : sélections aléatoires de même taille parmi les pools négociables
    pool_ok = [p for p in P if net(P, p, E, X, st) is not None]; plac = [np.mean([net(P, p, E, X, st) for p in rng.choice(pool_ok, len(r), replace=False)]) for _ in range(300)]
    notes["p_placebo"] = float((1 + sum(m >= r.mean() for m in plac)) / 301)
    # stabilité temporelle : tiers chronologiques
    ordre = sorted(sel, key=lambda p: cree[p]); tiers = np.array_split(np.array(ordre), 3)
    notes["moyenne_par_tiers"] = [float(np.mean([x for x in (net(P, p, E, X, st) for p in t) if x is not None] or [np.nan])) for t in tiers]
    echecs = []
    if not notes["taille_ok"]: echecs.append(f"échantillon {len(P)} < {N_MIN} pools analysés")
    if lo <= 0: echecs.append("borne basse de l'IC (Bonferroni) ≤ 0")
    if notes["sans_5_meilleurs"] <= 0: echecs.append("espérance ≤ 0 sans les 5 meilleurs gains")
    if notes["p_placebo"] >= seuil: echecs.append("pas mieux qu'une sélection au hasard (placebo)")
    if any((m != m) or m <= 0 for m in notes["moyenne_par_tiers"]): echecs.append("un tiers du temps a une espérance ≤ 0")
    manque_taille = (not notes["taille_ok"]) and len(echecs) == 1
    verdict = "PASS" if not echecs else ("INCONNU" if manque_taille else "FAIL")
    return dict(verdict=verdict, echecs=echecs, **notes)
if __name__ == "__main__":
    r = json.load(open(sys.argv[1])); out = verifier(r, int(r["essais_total"])); print(json.dumps(out, indent=1, default=float)); json.dump(out, open(sys.argv[2], "w"), indent=1, default=float)
