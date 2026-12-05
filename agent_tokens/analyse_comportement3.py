"""COMPORTEMENTS AVANCÉS II (5 archétypes décrits par Lhassan) — variables mesurables FIGÉES avant lecture, tests À DEUX CÔTÉS, Bonferroni 0,05/5 = 0,01 ; résultat : rendement 10->60 min (liq >= 1000 $ au créneau 10, mort = -100 %).
K1 BOTS AUTOMATISÉS : part des transactions venant de portefeuilles à >= 4 transactions dont les intervalles sont réguliers (coefficient de variation < 0,5) dans les 10 premières minutes.
K2 PORTEFEUILLES COORDONNÉS : nombre maximal d'acheteurs DISTINCTS dans une fenêtre glissante de 10 secondes.
K3 ACCUMULATION PRÉPARÉE : plus grand rapport (USD achetés 2e moitié / 1re moitié des achats) parmi les portefeuilles à >= 4 achats (plafonné à 10) ; 0 si aucun.
K4 RÉACTION À L'ÉVÉNEMENT (création du pool) : part du volume d'achat USD dans les 30 s suivant la 1re transaction observée ; seulement pour les pools non tronqués (< 290 transactions retournées).
K5 COPIE DE PORTEFEUILLE : nombre de paires (meneur, suiveur) déjà observées dans >= 1 jeton ANTÉRIEUR avec le suiveur achetant 1 à 30 s après le meneur, et de nouveau présentes ici (aucune information du futur : seuls les jetons créés avant).
Limites : GeckoTerminal ne rend que les ~300 dernières transactions ; horodatage à la seconde ; « bot » et « coordination » sont des signatures statistiques, pas des identités. Rien n'est exploitable sans validation prospective et coûts réels."""
import sqlite3, sys, os, json, time
import numpy as np
from collections import defaultdict
ICI = os.path.dirname(os.path.abspath(__file__)); GEL = os.path.join(ICI, "gel_comportement3.json")
if len(sys.argv) > 1 and sys.argv[1] == "gel": json.dump({"gel_ts": time.time(), "note": "K1-K5 figés, tests à deux côtés"}, open(GEL, "w")); print("gelé"); sys.exit()
gel = json.load(open(GEL))["gel_ts"] if os.path.exists(GEL) else 0
P = sqlite3.connect(f"file:{ICI}/donnees/tokens.db?mode=ro", uri=True); Cn = sqlite3.connect(f"file:{ICI}/donnees/comportement.db?mode=ro", uri=True)
cree = dict(P.execute("SELECT pool, cree FROM pools")); sn = defaultdict(dict)
for pool, slot, prix, liq in P.execute("SELECT pool, slot, prix, liq FROM snaps WHERE slot IN (10,60)"): sn[pool][slot] = (prix, liq)
tr = defaultdict(list)
for pool, ts, w, k, usd in Cn.execute("SELECT pool, ts, wallet, kind, usd FROM trades ORDER BY ts"): tr[pool].append((ts, w, k, usd))
def rend(pool):
    s = sn.get(pool, {})
    if 10 in s and 60 in s and s[10][0] and (s[10][1] or 0) >= 1000: return (s[60][0] / s[10][0] - 1) if (s[60][0] and (s[60][1] or 0) >= 500) else -1.0
    return np.nan
paires = defaultdict(int); rows = []
for pool in sorted(tr, key=lambda p: cree[p]):
    c = cree[pool]; L = tr[pool]; E = [x for x in L if x[0] <= c + 600]
    if len(E) < 5: continue
    par = defaultdict(list)
    for ts, w, k, u in E: par[w].append(ts)
    nbot = sum(len(v) for w, v in par.items() if len(v) >= 4 and np.std(np.diff(v)) / (np.mean(np.diff(v)) + 1e-9) < 0.5); k1 = nbot / len(E)
    B = [(ts, w, u) for ts, w, k, u in E if k == "buy"]; k2 = 0
    for i, (t0, _, _) in enumerate(B): k2 = max(k2, len({w for t, w, _ in B[i:] if t - t0 <= 10}))
    ratios = []
    for w in {w for _, w, _ in B}:
        a = [(t, u) for t, ww, u in B if ww == w]
        if len(a) >= 4: h = len(a) // 2; ratios.append(min(10.0, sum(u for _, u in a[h:]) / (sum(u for _, u in a[:h]) + 1e-9)))
    k3 = max(ratios) if ratios else 0.0
    k4 = np.nan
    if len(L) < 290 and B: t0 = min(x[0] for x in L); tot = sum(u for _, _, u in B) or 1; k4 = sum(u for t, _, u in B if t - t0 <= 30) / tot
    prem = {}
    for t, w, u in B: prem.setdefault(w, t)
    pr = sorted(prem.items(), key=lambda x: x[1]); ici = set()
    for i, (a, ta) in enumerate(pr):
        for b, tb in pr[i + 1:]:
            if tb - ta > 30: break
            if tb - ta >= 1: ici.add((a, b))
    k5 = sum(1 for p in ici if paires[p] >= 1)
    for p in ici: paires[p] += 1                                  # mis à jour APRÈS le calcul : seuls les jetons antérieurs comptent
    rows.append(dict(cree=c, K1=k1, K2=float(k2), K3=k3, K4=k4, K5=float(k5), r=rend(pool)))
print(f"pools avec transactions : {len(rows)} ; paires meneur-suiveur vues : {len(paires)} ; gel : {'oui' if gel else 'non'}")
rng = np.random.default_rng(0)
def rank(a): return np.argsort(np.argsort(a)).astype(float)
for nom, part in (("EXPLORATOIRE (avant gel)", lambda r: (not gel) or r["cree"] <= gel), ("CONFIRMATOIRE (après gel)", lambda r: gel and r["cree"] > gel)):
    sub = [r for r in rows if part(r)]; print(f"\n{nom} : {len(sub)} pools")
    for h in ("K1", "K2", "K3", "K4", "K5"):
        x = np.array([r[h] for r in sub]); yy = np.array([r["r"] for r in sub]); m = ~(np.isnan(x) | np.isnan(yy)); n = int(m.sum())
        if n < 100 or len(set(x[m])) < 2 or len(set(yy[m])) < 2: print(f"  {h}: n={n} : INCONNU (< 100 ou sans variation)"); continue
        obs = np.corrcoef(rank(x[m]), rank(yy[m]))[0, 1]; ge = sum(abs(np.corrcoef(rank(x[m]), rank(rng.permutation(yy[m])))[0, 1]) >= abs(obs) for _ in range(3000)); p = (1 + ge) / 3001
        print(f"  {h}: n={n} rho={obs:+.3f} p(2 côtés)={p:.4f} -> {'SURVIT (sens ' + ('+' if obs>0 else '-') + ')' if p<0.01 else '—'}")
