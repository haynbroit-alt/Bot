"""PAPIER EN CONDITIONS RÉELLES : achats et reventes SIMULÉS avec de vrais devis Jupiter (prix, impact, route, frais de DEX réels) ; aucune transaction, aucun portefeuille.
Cohorte TÉMOIN (sélection aveugle par hachage du pool, liquidité >= 1 000 $) puis, plus tard, cohorte MODÈLE (règle gelée). Position 20 $ USDC. Stop-loss : valeur de revente <= 65 % de la mise
(vérifié toutes les ~3 min : le trou est subi) ; sortie forcée à 60 min. Frais fixes réseau/pourboire : 0,30 $ aller-retour. Pas de route de revente à la sortie forcée = perte totale (jetons piégés).
Usage : papier_live.py temoin N  |  papier_live.py resume"""
import hashlib, json, os, sqlite3, sys, time, urllib.request, urllib.error
ICI = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(ICI, "donnees", "tokens.db"); LEDGER = os.path.join(ICI, "ledger_papier.jsonl")
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"; MISE = 20.0; STOP = 0.35; HOLD_MIN = 60; FIXE = 0.30
Q = "https://lite-api.jup.ag/swap/v1/quote?inputMint={}&outputMint={}&amount={}&slippageBps=500"
def quote(a, b, amt):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(Q.format(a, b, amt), headers={"User-Agent": "x"}), timeout=20))
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(15); continue
            return {"erreur": e.code} if e.code in (400, 404) else {"transitoire": e.code}     # 400/404 = pas de route confirmé ; le reste = panne, à réessayer
        except Exception: time.sleep(2)
    return {"transitoire": "x"}
def lire(): return [json.loads(x) for x in open(LEDGER)] if os.path.exists(LEDGER) else []
def ecrire(e): open(LEDGER, "a").write(json.dumps(e) + "\n")
def candidats(c, deja):
    now = time.time()
    r = c.execute("""SELECT p.pool, p.token, p.nom, s.liq, s.age FROM pools p JOIN snaps s ON s.pool=p.pool AND s.slot=10 WHERE p.cree BETWEEN ? AND ? AND s.liq >= 1000""", (now - 16 * 60, now - 10 * 60)).fetchall()
    return [x for x in r if x[0] not in deja and int(hashlib.sha256(x[0].encode()).hexdigest(), 16) % 5 == 0]   # 1 pool sur 5, choisi par hachage (aveugle, reproductible)
def run(n_cible, cohorte="temoin"):
    c = sqlite3.connect(DB); ouverts = {}
    while True:
        L = lire(); deja = {e["pool"] for e in L if e["type"] == "ouverture"}
        fermes = {e["pool"] for e in L if e["type"] == "cloture"}
        for e in L:
            if e["type"] == "ouverture" and e["pool"] not in fermes: ouverts[e["pool"]] = e
        if len(deja) < n_cible:
            for pool, tok, nom, liq, age in candidats(c, deja):
                if len(deja) >= n_cible: break
                q = quote(USDC, tok, int(MISE * 1e6)); time.sleep(1.2)
                if "transitoire" in q: continue       # panne : on réessaiera, ce n'est PAS « non négociable »
                if "outAmount" not in q: ecrire(dict(type="ouverture", cohorte=cohorte, pool=pool, token=tok, nom=nom, ts=time.time(), liq=liq, echec_route=1)); ecrire(dict(type="cloture", pool=pool, ts=time.time(), net=None, raison="pas de route d'achat (non négociable)")); deja.add(pool); continue
                e = dict(type="ouverture", cohorte=cohorte, pool=pool, token=tok, nom=nom, ts=time.time(), liq=liq, jetons=int(q["outAmount"]), impact_achat=float(q.get("priceImpactPct") or 0), echec_route=0)
                ecrire(e); ouverts[pool] = e; deja.add(pool)
        for pool, e in list(ouverts.items()):
            age = (time.time() - e["ts"]) / 60; forcer = age >= HOLD_MIN
            q = quote(e["token"], USDC, e["jetons"]); time.sleep(1.2)
            if "transitoire" in q: continue
            if "outAmount" not in q:
                if forcer: ecrire(dict(type="cloture", pool=pool, ts=time.time(), net=-1.0, raison="jetons piégés (pas de route de revente à 60 min)")); del ouverts[pool]
                continue
            val = int(q["outAmount"]) / 1e6
            if val <= MISE * (1 - STOP) or forcer:
                ecrire(dict(type="cloture", pool=pool, ts=time.time(), valeur=val, net=(val - FIXE) / MISE - 1, raison="stop-loss" if val <= MISE * (1 - STOP) else "sortie 60 min", age_min=age)); del ouverts[pool]
        if len(deja) >= n_cible and not ouverts: break
        time.sleep(150)
def resume():
    L = lire(); cl = [e for e in L if e["type"] == "cloture" and e.get("net") is not None]; no_route = sum(1 for e in L if e["type"] == "cloture" and e.get("net") is None)
    import statistics as st
    print(f"ouvertures {sum(1 for e in L if e['type']=='ouverture')}, clôturées avec résultat {len(cl)}, sans route d'achat {no_route}")
    if cl:
        v = [e["net"] for e in cl]; print(f"net moyen {st.mean(v):+.3f}  médian {st.median(v):+.3f}  part gagnante {sum(1 for x in v if x>0)/len(v):.2f}  pire {min(v):+.2f}  meilleur {max(v):+.2f}")
if __name__ == "__main__":
    resume() if sys.argv[1] == "resume" else run(int(sys.argv[2]))
