"""CONTRE-VÉRIFICATION de la calibration : le « non revendable » venait-il d'une VRAIE absence de route, ou d'une erreur de mesure (limite de débit 429, erreur réseau, délai) ?
Pour chaque pool liq >= LMIN : devis achat 20 $ ; devis revente avec le MESSAGE d'erreur conservé ; si échec, 2 nouvelles tentatives espacées (4 s) avec slippage 15 % et 98 % du montant. Aucune transaction."""
import json, sqlite3, sys, time, os, urllib.request, urllib.error
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees", "tokens.db"); USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
def q(a, b, amt, sl):
    u = f"https://lite-api.jup.ag/swap/v1/quote?inputMint={a}&outputMint={b}&amount={amt}&slippageBps={sl}"
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "x"}), timeout=20)), None
    except urllib.error.HTTPError as e:
        try: corps = e.read().decode()[:90]
        except Exception: corps = ""
        return None, f"HTTP {e.code} {corps}"
    except Exception as e: return None, f"réseau {type(e).__name__}"
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); now = time.time(); n = int(sys.argv[2]); LMIN = float(sys.argv[3])
rows = c.execute("""SELECT p.token, p.nom, s.liq FROM pools p JOIN snaps s ON s.pool=p.pool AND s.slot=(SELECT MAX(slot) FROM snaps WHERE pool=p.pool AND slot<=30 AND liq IS NOT NULL)
                    WHERE p.cree BETWEEN ? AND ? AND s.liq >= ? ORDER BY RANDOM() LIMIT ?""", (now - 60 * 60, now - 8 * 60, LMIN, n)).fetchall(); res = []
for tok, nom, liq in rows:
    q1, e1 = q(USDC, tok, 20_000_000, 500); time.sleep(1.2)
    if not q1 or "outAmount" not in q1: res.append(dict(nom=nom, liq=liq, etat="pas_de_route_achat", err=e1)); continue
    q2, e2 = q(tok, USDC, q1["outAmount"], 500); time.sleep(1.2); essais = [e2]
    if not q2:
        for amt in (int(int(q1["outAmount"]) * 0.98), int(int(q1["outAmount"]) * 0.98)):
            time.sleep(4); q2, e3 = q(tok, USDC, amt, 1500); essais.append(e3)
            if q2: break
    if q2: res.append(dict(nom=nom, liq=liq, etat="revendable" if not essais[0] else "revendable_apres_nouvel_essai", premier_echec=essais[0], aller_retour=1 - int(q2["outAmount"]) / 1e6 / 20))
    else: res.append(dict(nom=nom, liq=liq, etat="non_revendable", erreurs=essais))
json.dump(res, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(Counter(r["etat"] for r in res)); print(Counter((r.get("erreurs") or [r.get("err")])[0] for r in res if r["etat"] != "revendable"))
