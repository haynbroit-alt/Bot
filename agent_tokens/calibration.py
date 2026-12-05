"""CALIBRATION DES COÛTS RÉELS (devis Jupiter, aucune transaction) : pour des pools de 8 à 40 min de vie, devis d'achat de 20 $ USDC -> token puis devis de revente immédiate
de ce montant de jetons -> USDC. Coût aller-retour réel = 1 - USDC_récupérés/20. Compare au modèle (frais 1 %/côté + S/(liq/2)). Pools sans route = non négociables (compté).
Usage : calibration.py sortie.json [n_max]"""
import json, sqlite3, sys, time, os, urllib.request, urllib.error
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees", "tokens.db"); USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
Q = "https://lite-api.jup.ag/swap/v1/quote?inputMint={}&outputMint={}&amount={}&slippageBps=500"
def quote(a, b, amt):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(Q.format(a, b, amt), headers={"User-Agent": "x"}), timeout=20))
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(15); continue
            return {"erreur": e.code}
        except Exception: time.sleep(2)
    return {"erreur": "x"}
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); now = time.time(); n = int(sys.argv[2]) if len(sys.argv) > 2 else 120; LMIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
rows = c.execute("""SELECT p.token, p.nom, s.liq, s.age FROM pools p JOIN snaps s ON s.pool=p.pool AND s.slot=(SELECT MAX(slot) FROM snaps WHERE pool=p.pool AND slot<=30 AND liq IS NOT NULL)
                    WHERE p.cree BETWEEN ? AND ? AND s.liq >= ? ORDER BY RANDOM() LIMIT ?""", (now - 60 * 60, now - 8 * 60, LMIN, n)).fetchall()
res = []
for tok, nom, liq, age in rows:
    q1 = quote(USDC, tok, 20_000_000); time.sleep(1.1)
    if "outAmount" not in q1: res.append(dict(nom=nom, liq=liq, route=0, err=str(q1.get("erreur", q1.get("error", "?")))[:40])); continue
    q2 = quote(tok, USDC, q1["outAmount"]); time.sleep(1.1)
    if "outAmount" not in q2: res.append(dict(nom=nom, liq=liq, route=1, revente=0)); continue
    back = int(q2["outAmount"]) / 1e6
    res.append(dict(nom=nom, liq=liq, route=1, revente=1, aller_retour=1 - back / 20, impact_achat=float(q1.get("priceImpactPct") or 0), modele=2 * (0.01 + 20 / (liq / 2)) if liq else 9.99))
json.dump(res, open(sys.argv[1], "w"), indent=1)
ok = [r for r in res if r.get("revente")]
print(f"{len(res)} pools ; sans route d'achat {sum(1 for r in res if not r['route'])} ; achetables mais sans route de revente {sum(1 for r in res if r['route'] and not r.get('revente'))} ; aller-retour mesuré {len(ok)}")
import statistics as st
for lo, hi in ((0, 5000), (5000, 15000), (15000, 50000), (50000, 1e12)):
    z = [r for r in ok if lo <= r["liq"] < hi]
    if z: print(f"liq {lo:>6.0f}-{hi:<8.0f} n={len(z):3d}  aller-retour réel médian {st.median(r['aller_retour'] for r in z):+.3f}  moyen {st.mean(r['aller_retour'] for r in z):+.3f}  modèle médian {st.median(r['modele'] for r in z):.3f}")
