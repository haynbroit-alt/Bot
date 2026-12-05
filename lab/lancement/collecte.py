"""Jetons neufs Solana, collecte en direct (la liste GeckoTerminal ne remonte que de quelques minutes).
Phase 1 (60 min) : toutes les 5 min, relever les pools créés (pages 1-3), sans filtre.
Phase 2 : à T+3h15, sous-échantillon ALÉATOIRE (graine fixe, 250 pools max) -> bougies 1 min depuis la création. Aucune sélection sur le résultat.
Usage : python3 collecte.py sortie.json"""
import json, random, sys, time, urllib.request
H = {"User-Agent": "x", "Accept": "application/json"}
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))
        except Exception: time.sleep(4 + 4 * i)
    return None
pools = {}; t0 = time.time()
while time.time() - t0 < 3600:
    for p in (1, 2, 3):
        d = get(f"https://api.geckoterminal.com/api/v2/networks/solana/new_pools?page={p}"); time.sleep(2.2)
        if not d: continue
        for x in d["data"]:
            a = x["attributes"]
            if a["address"] in pools: continue
            ts = time.mktime(time.strptime(a["pool_created_at"][:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
            pools[a["address"]] = {"pool": a["address"], "nom": a["name"], "cree": ts, "liq0": float(a.get("reserve_in_usd") or 0)}
    print("pools", len(pools), file=sys.stderr, flush=True)
    time.sleep(240)
print("phase1", len(pools), file=sys.stderr, flush=True)
while time.time() - t0 < 3 * 3600 + 900: time.sleep(30)
ids = sorted(pools); random.Random(42).shuffle(ids); res = []
for a in ids[:250]:
    d = get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{a}/ohlcv/minute?aggregate=1&limit=1000&currency=usd"); time.sleep(2.2)
    o = pools[a]; o["bougies"] = sorted(d["data"]["attributes"]["ohlcv_list"]) if d else []
    res.append(o)
json.dump(res, open(sys.argv[1], "w"))
print("FIN", len(res), file=sys.stderr, flush=True)
