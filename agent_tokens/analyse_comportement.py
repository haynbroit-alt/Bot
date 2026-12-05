"""MOTEUR DE COMPORTEMENTS (couche 2) : les portefeuilles qui entrent dans les 10 premières minutes d'un jeton prédisent-ils sa survie et son rendement ? + relations cachées (portefeuilles répétés entre jetons).
PRÉ-ENREGISTRÉ (5 tests, Bonferroni 0,05/5 = 0,01 ; signe attendu écrit avant lecture ; explo = pools créés avant gel_ts, confirmation = après) :
HB1 concentration : part du plus gros portefeuille dans le volume USD des 10 premières minutes -> survie à 60 min (-)
HB2 diversité : portefeuilles distincts / nombre de transactions -> survie à 60 min (+)
HB3 réseau : part des acheteurs déjà vus sur >= 2 AUTRES jetons de la base (bots/initiés en série) -> rendement 10->60 min (-)
HB4 pression d'achat : achats USD / (achats + ventes USD) sur 10 min -> rendement 10->60 min (+)
HB5 accélération (anticipation) : transactions minutes 5-10 / (transactions minutes 0-5 + 1) -> rendement 10->60 min (+)
Survie = prix présent et liquidité >= 500 $ au créneau 60 ; rendement = prix60/prix10 - 1 pour liq >= 1000 $ au créneau 10 (mort = -100 %). Nul : permutation (3000). Rien n'est exploitable sans validation prospective."""
import sqlite3, sys, os, json, time
import numpy as np
from collections import defaultdict
ICI = os.path.dirname(os.path.abspath(__file__)); P = sqlite3.connect(f"file:{ICI}/donnees/tokens.db?mode=ro", uri=True); Cn = sqlite3.connect(f"file:{ICI}/donnees/comportement.db?mode=ro", uri=True)
GEL = os.path.join(ICI, "gel_comportement.json")
if len(sys.argv) > 1 and sys.argv[1] == "gel": json.dump({"gel_ts": time.time(), "note": "hypothèses HB1-HB5 figées"}, open(GEL, "w")); print("gelé"); sys.exit()
gel = json.load(open(GEL))["gel_ts"] if os.path.exists(GEL) else 0
cree = dict(P.execute("SELECT pool, cree FROM pools")); snaps = defaultdict(dict)
for pool, slot, prix, liq in P.execute("SELECT pool, slot, prix, liq FROM snaps WHERE slot IN (10,60)"): snaps[pool][slot] = (prix, liq)
tr = defaultdict(list)
for pool, ts, w, k, usd in Cn.execute("SELECT pool, ts, wallet, kind, usd FROM trades"): tr[pool].append((ts, w, k, usd))
vus = defaultdict(set)
for pool, L in tr.items():
    for ts, w, k, usd in L:
        if k == "buy": vus[w].add(pool)
rows = []
for pool, L in tr.items():
    c = cree[pool]; E = [x for x in L if x[0] <= c + 600]
    if len(E) < 5: continue
    vol = defaultdict(float)
    for ts, w, k, usd in E: vol[w] += usd
    tot = sum(vol.values()) or 1; buys = sum(u for _, _, k, u in E if k == "buy"); sells = sum(u for _, _, k, u in E if k == "sell")
    acheteurs = {w for _, w, k, _ in E if k == "buy"}; serial = np.mean([len(vus[w] - {pool}) >= 2 for w in acheteurs]) if acheteurs else np.nan
    early = sum(1 for x in E if x[0] <= c + 300); late = len(E) - early; s = snaps.get(pool, {}); surv = ret = np.nan
    if 60 in s: surv = float(bool(s[60][0] and (s[60][1] or 0) >= 500))
    if 10 in s and 60 in s and s[10][0] and (s[10][1] or 0) >= 1000: ret = (s[60][0] / s[10][0] - 1) if (s[60][0] and (s[60][1] or 0) >= 500) else -1.0
    rows.append(dict(pool=pool, cree=c, HB1=max(vol.values()) / tot, HB2=len(vol) / len(E), HB3=serial, HB4=buys / (buys + sells) if buys + sells else np.nan, HB5=late / (early + 1), surv=surv, ret=ret))
print(f"pools avec transactions : {len(rows)} ; portefeuilles distincts : {len(vus)} ; gel : {'oui' if gel else 'non (tout est exploratoire)'}")
SPEC = {"HB1": ("surv", -1), "HB2": ("surv", 1), "HB3": ("ret", -1), "HB4": ("ret", 1), "HB5": ("ret", 1)}; rng = np.random.default_rng(0)
def rank(a): return np.argsort(np.argsort(a)).astype(float)
for nom, part in (("EXPLORATOIRE (avant gel)", lambda r: r["cree"] <= gel or not gel), ("CONFIRMATOIRE (après gel)", lambda r: gel and r["cree"] > gel)):
    sub = [r for r in rows if part(r)]; print(f"\n{nom} : {len(sub)} pools")
    for h, (y, sg) in SPEC.items():
        x = np.array([r[h] for r in sub]); yy = np.array([r[y] for r in sub]); m = ~(np.isnan(x) | np.isnan(yy)); n = int(m.sum())
        if n < 100 or len(set(yy[m])) < 2: print(f"  {h} -> {y}: n={n} : INCONNU (< 100 ou sans variation)"); continue
        obs = np.corrcoef(rank(x[m]), rank(yy[m]))[0, 1]; ge = sum(sg * np.corrcoef(rank(x[m]), rank(rng.permutation(yy[m])))[0, 1] >= sg * obs for _ in range(3000)); p = (1 + ge) / 3001
        print(f"  {h} -> {y}: n={n} rho={obs:+.3f} (attendu {'+' if sg>0 else '-'}) p={p:.4f} -> {'SURVIT' if sg*obs>0 and p<0.01 else '—'}")
