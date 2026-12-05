"""COMPORTEMENTS AVANCÉS (5 motifs décrits par Lhassan) — traduits en variables mesurables, FIGÉS avant lecture, tests À DEUX CÔTÉS (le signe n'est pas supposé), Bonferroni 0,05/5 = 0,01.
Résultat commun : rendement 10->60 min (prix créneau 60 / prix créneau 10 - 1, mort = -100 %), pools avec liquidité >= 1000 $ au créneau 10. Données : transactions publiques des 10 premières minutes (GeckoTerminal), base comportement.db.
M1 ACCUMULATION SILENCIEUSE : part du volume d'achat USD venant de portefeuilles ayant >= 3 achats distincts dans les 10 min, UNIQUEMENT si le prix a varié de < +15 % entre créneaux 5 et 10 (sinon donnée absente : ce n'est pas « silencieux »).
M2 PRÉPARATION COLLECTIVE : nombre maximal d'acheteurs précoces en commun avec UN autre jeton de la base (recouvrement) ; un groupe qui entre ensemble partout est un groupe lié (liaison on-chain par source de financement : non mesurée, voir limites).
M3 POSITIONS RÉCURRENTES (« smart wallets ») : nombre d'acheteurs précoces ayant été acheteurs précoces d'AU MOINS 2 jetons créés > 70 min plus tôt dont le rendement 10->60 a dépassé +30 % (aucune information du futur : seuls des jetons dont le résultat est connu).
M4 PRÉPARATION DE LIQUIDITÉ : liquidité créneau 15 / liquidité créneau 5 (croissance) -> rendement 15->60 min.
M5 ROTATION DE CAPITAL : part des acheteurs précoces qui ont VENDU un AUTRE jeton de la base dans les 30 min avant leur premier achat ici.
Limites : GeckoTerminal ne rend que les ~300 dernières transactions (pools très actifs : début tronqué) ; « portefeuilles liés » = co-apparition, pas lien de propriété prouvé ; survivants non concernés (jetons neufs) ; AUCUN résultat exploitable sans validation prospective et coûts réels."""
import sqlite3, sys, os, json, time
import numpy as np
from collections import defaultdict
ICI = os.path.dirname(os.path.abspath(__file__)); GEL = os.path.join(ICI, "gel_comportement2.json")
if len(sys.argv) > 1 and sys.argv[1] == "gel": json.dump({"gel_ts": time.time(), "note": "M1-M5 figés, tests à deux côtés"}, open(GEL, "w")); print("gelé"); sys.exit()
gel = json.load(open(GEL))["gel_ts"] if os.path.exists(GEL) else 0
P = sqlite3.connect(f"file:{ICI}/donnees/tokens.db?mode=ro", uri=True); Cn = sqlite3.connect(f"file:{ICI}/donnees/comportement.db?mode=ro", uri=True)
cree = dict(P.execute("SELECT pool, cree FROM pools")); sn = defaultdict(dict)
for pool, slot, prix, liq in P.execute("SELECT pool, slot, prix, liq FROM snaps WHERE slot IN (5,10,15,60)"): sn[pool][slot] = (prix, liq)
tr = defaultdict(list)
for pool, ts, w, k, usd in Cn.execute("SELECT pool, ts, wallet, kind, usd FROM trades"): tr[pool].append((ts, w, k, usd))
def rend(pool, a, b):
    s = sn.get(pool, {})
    if a in s and b in s and s[a][0] and (s[a][1] or 0) >= 1000: return (s[b][0] / s[a][0] - 1) if (s[b][0] and (s[b][1] or 0) >= 500) else -1.0
    return np.nan
early = {}; ventes = defaultdict(list)                                     # portefeuille -> [(ts, pool)] de ventes
for pool, L in tr.items():
    c = cree[pool]; early[pool] = {w for ts, w, k, u in L if k == "buy" and ts <= c + 600}
    for ts, w, k, u in L:
        if k == "sell": ventes[w].append((ts, pool))
inv = defaultdict(set)
for pool, B in early.items():
    for w in B: inv[w].add(pool)
rows = []
for pool, L in tr.items():
    c = cree[pool]; E = [x for x in L if x[0] <= c + 600]; B = early[pool]
    if len(E) < 5 or not B: continue
    buys = [x for x in E if x[2] == "buy"]; nb = defaultdict(int); vb = defaultdict(float)
    for ts, w, k, u in buys: nb[w] += 1; vb[w] += u
    tot = sum(vb.values()) or 1; s = sn.get(pool, {}); m1 = np.nan
    if 5 in s and 10 in s and s[5][0] and s[10][0] and s[10][0] / s[5][0] - 1 < 0.15: m1 = sum(v for w, v in vb.items() if nb[w] >= 3) / tot
    ov = defaultdict(int)
    for w in B:
        for q in inv[w] - {pool}: ov[q] += 1
    m2 = max(ov.values()) if ov else 0
    smart = 0
    for w in B:
        bons = [q for q in inv[w] - {pool} if cree[q] < c - 70 * 60 and rend(q, 10, 60) > 0.30]
        smart += len(bons) >= 2
    m4 = (s[15][1] / s[5][1]) if 5 in s and 15 in s and s[5][1] and s[15][1] and s[5][1] > 0 else np.nan
    firstbuy = {}
    for ts, w, k, u in sorted(buys): firstbuy.setdefault(w, ts)
    rot = np.mean([any(pq != pool and fb - 1800 <= ts < fb for ts, pq in ventes[w]) for w, fb in firstbuy.items()]) if firstbuy else np.nan
    rows.append(dict(cree=c, M1=m1, M2=float(m2), M3=float(smart), M4=m4, M5=rot, r10=rend(pool, 10, 60), r15=rend(pool, 15, 60)))
print(f"pools avec transactions : {len(rows)} ; portefeuilles précoces : {len(inv)} ; gel : {'oui' if gel else 'non'}")
SPEC = {"M1": "r10", "M2": "r10", "M3": "r10", "M4": "r15", "M5": "r10"}; rng = np.random.default_rng(0)
def rank(a): return np.argsort(np.argsort(a)).astype(float)
for nom, part in (("EXPLORATOIRE (avant gel)", lambda r: (not gel) or r["cree"] <= gel), ("CONFIRMATOIRE (après gel)", lambda r: gel and r["cree"] > gel)):
    sub = [r for r in rows if part(r)]; print(f"\n{nom} : {len(sub)} pools")
    for h, y in SPEC.items():
        x = np.array([r[h] for r in sub]); yy = np.array([r[y] for r in sub]); m = ~(np.isnan(x) | np.isnan(yy)); n = int(m.sum())
        if n < 100 or len(set(x[m])) < 2 or len(set(yy[m])) < 2: print(f"  {h}: n={n} : INCONNU (< 100 ou sans variation)"); continue
        obs = np.corrcoef(rank(x[m]), rank(yy[m]))[0, 1]; ge = sum(abs(np.corrcoef(rank(x[m]), rank(rng.permutation(yy[m])))[0, 1]) >= abs(obs) for _ in range(3000)); p = (1 + ge) / 3001
        print(f"  {h}: n={n} rho={obs:+.3f} p(2 côtés)={p:.4f} -> {'SURVIT (sens ' + ('+' if obs>0 else '-') + ')' if p<0.01 else '—'}")
