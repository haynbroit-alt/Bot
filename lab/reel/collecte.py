"""Collecte publique, lecture seule : pools Solana (tendance + nouveaux) puis bougies 1 min (1000 max, ~16 h) via GeckoTerminal sans clé.
Aucune donnée personnelle envoyée. Étalé (6 s entre appels). Sortie : JSON {pool: [[ts,o,h,l,c,v],...]} + métadonnées."""
import json, sys, time, urllib.request
B = "https://api.geckoterminal.com/api/v2/networks/solana"
def get(u, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"Accept": "application/json", "User-Agent": "recherche-lecture-seule"}), timeout=20) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(15 * (i + 1))
    return None
out_path, n_max = sys.argv[1], int(sys.argv[2])
pools = {}
for src in ("trending_pools?page=1", "trending_pools?page=2", "new_pools?page=1", "new_pools?page=2", "new_pools?page=3", "pools?page=1", "pools?page=2", "pools?page=3"):
    d = get(f"{B}/{src}"); time.sleep(6)
    for p in (d or {}).get("data", []):
        a = p["attributes"]
        pools[p["id"].split("_", 1)[1]] = {"nom": a.get("name"), "liq": float(a.get("reserve_in_usd") or 0), "cree": a.get("pool_created_at"), "src": src.split("?")[0]}
print("pools candidats:", len(pools), flush=True)
res = {}
for addr, m in list(pools.items())[:n_max]:
    d = get(f"{B}/pools/{addr}/ohlcv/minute?aggregate=1&limit=1000&currency=usd")
    time.sleep(6)
    L = ((d or {}).get("data") or {}).get("attributes", {}).get("ohlcv_list")
    if L and len(L) >= 300:
        res[addr] = {"meta": m, "bougies": sorted(L)}
    print(len(res), addr[:8], len(L or []), flush=True)
json.dump(res, open(out_path, "w"))
print("FIN", len(res))
