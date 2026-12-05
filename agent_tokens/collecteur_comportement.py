"""COUCHE « COMPORTEMENT » : pour chaque pool neuf (liquidité >= 1000 $ à un instant), récupère les transactions publiques (GeckoTerminal /trades : portefeuille, achat/vente, montant USD)
une fois, entre 9 et 30 min de vie. Base séparée (donnees/comportement.db). Débit volontairement bas (1 appel / 7 s) pour ne pas gêner le collecteur de prix. Aucune transaction réelle."""
import json, sqlite3, time, os, sys, urllib.request, urllib.error
ICI = os.path.dirname(os.path.abspath(__file__)); DBP = os.path.join(ICI, "donnees", "tokens.db"); DBC = os.path.join(ICI, "donnees", "comportement.db")
def get(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "x", "Accept": "application/json"}), timeout=25)), None
    except urllib.error.HTTPError as e: return None, e.code
    except Exception: return None, "x"
cc = sqlite3.connect(DBC); cc.execute("CREATE TABLE IF NOT EXISTS trades(pool TEXT, ts REAL, wallet TEXT, kind TEXT, usd REAL)"); cc.execute("CREATE TABLE IF NOT EXISTS faits(pool TEXT PRIMARY KEY, ts_fetch REAL, n INTEGER, plus_ancien REAL)"); cc.commit()
while True:
    try:
        cp = sqlite3.connect(f"file:{DBP}?mode=ro", uri=True); now = time.time()
        cand = cp.execute("""SELECT p.pool, p.cree FROM pools p WHERE p.cree BETWEEN ? AND ? AND EXISTS (SELECT 1 FROM snaps s WHERE s.pool=p.pool AND s.liq>=1000) ORDER BY p.cree DESC""", (now - 30 * 60, now - 9 * 60)).fetchall(); cp.close()
        faits = {r[0] for r in cc.execute("SELECT pool FROM faits")}; todo = [(p, c) for p, c in cand if p not in faits]
        if not todo: time.sleep(30); continue
        pool, cree = todo[0]; r, err = get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/trades")
        if err == 429: time.sleep(60); continue
        rows = []
        for x in (r or {}).get("data", []):
            a = x["attributes"]
            try: ts = time.mktime(time.strptime(a["block_timestamp"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone; rows.append((pool, ts, a["tx_from_address"], a["kind"], float(a["volume_in_usd"][:20])))
            except Exception: pass
        cc.executemany("INSERT INTO trades VALUES (?,?,?,?,?)", rows); cc.execute("INSERT OR REPLACE INTO faits VALUES (?,?,?,?)", (pool, now, len(rows), min([x[1] for x in rows]) if rows else None)); cc.commit()
        time.sleep(7)
    except Exception as e:
        print("erreur", e, flush=True); time.sleep(20)
