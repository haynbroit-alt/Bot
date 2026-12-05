"""Coût réel d'un aller-retour par devis Jupiter (gratuit, sans clé, AUCUN ordre, rien n'est signé).
Pour chaque pool : mint + liquidité via DexScreener, puis devis achat (SOL -> jeton) et devis revente du montant obtenu.
coût = 1 - SOL_récupéré / SOL_dépensé (frais AMM + impact + spread ; hors frais réseau fixes)."""
import json, sys, time, urllib.request, urllib.parse
SOL = "So11111111111111111111111111111111111111112"
def get(u):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "recherche-lecture-seule"}), timeout=20) as r:
                return json.load(r)
        except Exception: time.sleep(5 * (i + 1))
pools = list(json.load(open(sys.argv[1])).keys()); out = sys.argv[2]
sol_usd = int(get(f"https://lite-api.jup.ag/swap/v1/quote?inputMint={SOL}&outputMint=EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v&amount=1000000000")["outAmount"]) / 1e6
print("SOL =", sol_usd, "$", flush=True)
info = {}
for i in range(0, len(pools), 30):
    d = get("https://api.dexscreener.com/latest/dex/pairs/solana/" + ",".join(pools[i:i + 30])) or {}
    for p in d.get("pairs") or []:
        info[p["pairAddress"]] = {"mint": p["baseToken"]["address"], "sym": p["baseToken"]["symbol"], "liq": (p.get("liquidity") or {}).get("usd", 0), "quote": p["quoteToken"]["address"]}
    time.sleep(1)
res = []
for a, m in info.items():
    if m["quote"] != SOL: continue
    row = {"pool": a, **m}
    for usd in (5, 15):
        lam = int(usd / sol_usd * 1e9)
        q1 = get(f"https://lite-api.jup.ag/swap/v1/quote?inputMint={SOL}&outputMint={m['mint']}&amount={lam}&slippageBps=300"); time.sleep(2.2)
        if not q1 or "outAmount" not in q1: row[usd] = None; continue
        q2 = get(f"https://lite-api.jup.ag/swap/v1/quote?inputMint={m['mint']}&outputMint={SOL}&amount={q1['outAmount']}&slippageBps=300"); time.sleep(2.2)
        row[usd] = (1 - int(q2["outAmount"]) / lam) if q2 and "outAmount" in q2 else None
    res.append(row); print(m["sym"], round(m["liq"]), row[5], row[15], flush=True)
json.dump(res, open(out, "w")); print("FIN", len(res))
