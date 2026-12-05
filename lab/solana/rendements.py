"""Rendements 'sans trader' sur Solana (DefiLlama, public). H5 : un rendement stable >= 5 %/an existe avec TVL > 50 M$ ; on mesure l'écart entre APY annoncé et APY moyen réalisé (30 j)."""
import json, urllib.request
d = json.load(urllib.request.urlopen(urllib.request.Request("https://yields.llama.fi/pools", headers={"User-Agent": "recherche-lecture-seule"}), timeout=60))["data"]
sol = [p for p in d if p["chain"] == "Solana" and p["tvlUsd"] > 50e6 and p.get("apy") is not None]
sol.sort(key=lambda p: -p["tvlUsd"])
print(f"{len(sol)} pools Solana > 50 M$ de TVL sur {len(d)} pools au total")
print(f"{'projet':22s} {'actif':22s} {'TVL M$':>8s} {'APY':>6s} {'APY 30j':>8s} {'stable':>6s}")
for p in sol[:25]:
    print(f"{p['project'][:22]:22s} {p['symbol'][:22]:22s} {p['tvlUsd']/1e6:8.0f} {p['apy']:6.1f} {(p.get('apyMean30d') or 0):8.1f} {str(p.get('stablecoin')):>6s}")
st = [p for p in sol if p.get("stablecoin")]
print("stables : médiane APY 30j pondérée par TVL =", round(sum((p.get('apyMean30d') or 0) * p['tvlUsd'] for p in st) / max(sum(p['tvlUsd'] for p in st), 1), 2), "% ;", len(st), "pools")
