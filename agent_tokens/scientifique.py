"""LE SCIENTIFIQUE INDÉPENDANT (code séparé de etude.py : il ne l'importe pas ; il relit la base brute en lecture seule et refait les calculs).
Il CONTESTE : taille d'échantillon, censure à droite, regard dans le futur, doublons de token, nombre d'essais (journal append-only), placebo STRATIFIÉ sur la liquidité,
dépendance à un seul gain, stabilité temporelle, négociabilité. Seuils CALIBRÉS : permutations >= 20/seuil, bootstrap par blocs horaires, et auto-test (bruit/signal planté) obligatoire.
Verdict : PASS / FAIL / INCONNU (INCONNU = preuve insuffisante, jamais interprété comme PASS). Seuls les pools créés APRÈS la date de gel de la règle comptent."""
import hashlib, json, math, os, sqlite3, sys, time
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(ICI, "donnees", "tokens.db"); JOURNAL = os.path.join(ICI, "journal_essais.jsonl")
N_MIN = 20000; SLOTS = [5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 360, 720, 1440]
def lire():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); cree = {}; tok = {}
    for pool, token, cr in c.execute("SELECT pool, token, cree FROM pools ORDER BY cree"):
        cree[pool] = cr; tok.setdefault(token, pool)                      # un seul pool par token (le premier)
    garde = set(tok.values()); P = {}
    for pool, slot, prix, liq, age in c.execute("SELECT pool, slot, prix, liq, age FROM snaps"):
        if pool in garde: P.setdefault(pool, {})[slot] = (prix, liq, age)
    return P, {p: cree[p] for p in garde}
def net(d, E, X, stop, S=20.0):
    """recalcul INDÉPENDANT, mêmes hypothèses écrites de nouveau : frais 1 %, impact S/(liq/2), 0,30 $ fixes, liq >= max(3 S, 1000), liq < 500 ou prix vide (créneau présent) = perte totale ;
    créneau absent = non observé (jamais une perte). Retourne (rendement|None, liquidité d'entrée)."""
    if E not in d or X not in d: return None, None
    pe, le, ae = d[E]
    if not pe or pe <= 0 or not le or le < max(3 * S, 1000): return None, None
    if d[X][2] is not None and ae is not None and d[X][2] - ae < 0.5 * (X - E): return None, None
    tok = S * (1 - min(0.95, 0.01 + S / (le / 2))) / pe
    for s in [k for k in SLOTS if E < k <= X]:
        if s not in d: continue
        p, l, _ = d[s]
        if p is None or p != p or p <= 0 or l is None or l != l or l < 500: return -1.0, le
        v = tok * p
        if s == X or (stop is not None and v <= S * (1 - stop)): return (v * (1 - min(0.95, 0.01 + v / (l / 2))) - 0.30) / S - 1, le
    return None, None
def decision(r_sel, bins_sel, blocs_sel, r_uni, bins_uni, essais, rng, B_min=20000):
    """cœur statistique (testable sur données synthétiques). Placebo stratifié par classe de liquidité ; bootstrap par blocs ; seuil Bonferroni 0,05/essais ; nb de tirages >= 20/seuil."""
    seuil = 0.05 / max(1, essais); notes = {}
    uniq, inv = np.unique(blocs_sel, return_inverse=True); sums = np.bincount(inv, weights=r_sel); cnts = np.bincount(inv).astype(float); nb = len(uniq)
    B = int(min(200000, max(B_min, 4 / seuil))); bs = np.empty(B); k = 0
    while k < B:
        m = min(5000, B - k); idx = rng.integers(0, nb, (m, nb)); bs[k:k + m] = sums[idx].sum(1) / cnts[idx].sum(1); k += m
    notes["ic_bas_bonferroni"] = float(np.quantile(bs, seuil / 2)); notes["B_bootstrap"] = B
    P = int(min(200000, max(2000, math.ceil(20 / seuil)))); obs = r_sel.mean(); sup = 0
    pools_bin = {b: r_uni[bins_uni == b] for b in np.unique(bins_uni)}; need = {b: int((bins_sel == b).sum()) for b in np.unique(bins_sel)}
    for _ in range(P):
        m = np.mean(np.concatenate([rng.choice(pools_bin[b], n, replace=len(pools_bin[b]) < n) for b, n in need.items()])); sup += m >= obs
    notes["p_placebo_stratifie"] = (1 + sup) / (1 + P); notes["P_permutations"] = P; notes["seuil"] = seuil
    notes["moyenne_nette"] = float(obs); notes["sans_meilleur"] = float(np.sort(r_sel)[:-1].mean()); notes["sans_5_meilleurs"] = float(np.sort(r_sel)[:-5].mean())
    ordre = np.argsort(blocs_sel); tiers = np.array_split(r_sel[ordre], 3); notes["moyenne_par_tiers"] = [float(t.mean()) for t in tiers]
    return notes
def critique(notes):
    e = []
    if notes["ic_bas_bonferroni"] <= 0: e.append("borne basse de l'IC (blocs horaires, Bonferroni) ≤ 0")
    if notes["sans_5_meilleurs"] <= 0: e.append("espérance ≤ 0 sans les 5 meilleurs gains")
    if notes["p_placebo_stratifie"] >= notes["seuil"]: e.append("pas mieux qu'une sélection au hasard de même liquidité (placebo stratifié)")
    if any(m <= 0 for m in notes["moyenne_par_tiers"]): e.append("un tiers chronologique a une espérance ≤ 0")
    return e
def autotest(seed=0):
    """le vérificateur se juge lui-même : bruit pur (doit presque jamais PASS) et signal planté (doit PASS)."""
    rng = np.random.default_rng(seed); n = 6000; out = {}
    for nom, edge in (("bruit", 0.0), ("plante_+8%", 0.08), ("plante_+15%", 0.15), ("plante_+25%", 0.25)):
        passes = 0; essais = 150
        for rep in range(6):
            r = rng.standard_t(3, n) * 0.25 - 0.06; bins = rng.integers(0, 4, n); blocs = rng.integers(0, 400, n)
            sel = rng.choice(n, 300, replace=False); r2 = r.copy(); r2[sel] += edge
            notes = decision(r2[sel], bins[sel], blocs[sel], r2, bins, essais, rng, B_min=5000); passes += not critique(notes)
        out[nom] = f"{passes}/6 PASS"
    return out
def verifier(regle):
    """regle = dict(E, X, stop, gel_ts, hash, score_pools=[pool,…] choisis AVANT gel_ts par règle figée) ; essais_total lu dans le journal append-only."""
    P, cree = lire(); E, X, st = regle["E"], regle["X"], regle.get("stop"); essais = int(sum(1 for _ in open(JOURNAL)) if os.path.exists(JOURNAL) else 0) + 183
    now = time.time(); mur = lambda p: cree[p] <= now - (1.5 * X + 3) * 60 and cree[p] > regle["gel_ts"]       # pools créés APRÈS le gel et assez vieux
    uni = [(p, *net(P[p], E, X, st)) for p in P if mur(p)]; uni = [(p, r, le) for p, r, le in uni if r is not None]
    notes = dict(n_pools_dedoublonnes=len(P), n_negociables_apres_gel=len(uni), taille_ok=len(P) >= N_MIN, essais_total=essais, autotest=autotest())
    sel = set(regle.get("score_pools", [])); S = [(p, r, le) for p, r, le in uni if p in sel]; notes["n_selection"] = len(S)
    if len(S) < 100: return dict(verdict="INCONNU", raison="moins de 100 transactions simulées après gel dans la sélection", **notes)
    liqs = np.array([le for _, _, le in uni]); qs = np.quantile(liqs, [0.25, 0.5, 0.75]); b = lambda x: np.digitize(x, qs)
    r_u = np.array([r for _, r, _ in uni]); b_u = b(liqs); r_s = np.array([r for _, r, _ in S]); b_s = b(np.array([le for _, _, le in S])); bl_s = np.array([int(cree[p] // 3600) for p, _, _ in S])
    notes.update(decision(r_s, b_s, bl_s, r_u, b_u, essais, np.random.default_rng(2))); echecs = critique(notes)
    if not notes["taille_ok"]: echecs.append(f"échantillon {len(P)} < {N_MIN} pools analysés")
    verdict = "PASS" if not echecs else ("INCONNU" if echecs == [f"échantillon {len(P)} < {N_MIN} pools analysés"] else "FAIL")
    return dict(verdict=verdict, echecs=echecs, hash_regle=regle.get("hash"), **notes)
if __name__ == "__main__":
    if sys.argv[1] == "autotest": print(json.dumps(autotest(), ensure_ascii=False)); sys.exit()
    r = json.load(open(sys.argv[1])); out = verifier(r); print(json.dumps(out, indent=1, default=float, ensure_ascii=False)); json.dump(out, open(sys.argv[2], "w"), indent=1, default=float)
