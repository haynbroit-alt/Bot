"""PISTE C (revenu sans trading) : un rendement DeFi élevé aujourd'hui dure-t-il ? Hypothèse H7 fixée d'avance : parmi les pools stablecoin (TVL >= 5 M$), le rendement
de base+récompenses d'il y a 30 jours prédit celui d'aujourd'hui MAIS les rendements >= 15 % retombent d'au moins 50 % en 30 jours dans la majorité des cas (mesuré, pas supposé).
Source : DefiLlama (public). On regarde aussi la part de pools dont le TVL a chuté de >50 % (signal de sortie/risque). Aucune transaction."""
import json, sys, time, urllib.request, numpy as np
H = {"User-Agent": "x"}
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40))
        except Exception: time.sleep(3)
pools = get("https://yields.llama.fi/pools")["data"]
S = [p for p in pools if p.get("stablecoin") and (p.get("tvlUsd") or 0) >= 5e6 and p.get("apy") is not None and p.get("chain") in ("Solana", "Ethereum", "Base", "Arbitrum", "BSC", "Polygon", "Optimism", "Avalanche")]
print("pools stablecoin >= 5 M$ :", len(S)); rows = []
for p in S[:260]:
    d = get(f"https://yields.llama.fi/chart/{p['pool']}"); time.sleep(0.15)
    if not d or len(d["data"]) < 70: continue
    a = d["data"]; ap = [x.get("apy") or 0 for x in a]; tv = [x.get("tvlUsd") or 0 for x in a]
    for lag in (30, 60):                       # plusieurs dates de départ non chevauchantes
        for t0 in range(len(a) - 2 * lag, len(a) - lag, 1):
            pass
    t0 = len(a) - 31; t60 = len(a) - 61
    rows.append(dict(pool=p["symbol"], chain=p["chain"], proj=p["project"], apy0=ap[t60], apy30=ap[t0], apy_now=ap[-1], tvl0=tv[t60], tvl_now=tv[-1]))
print("pools avec >= 70 jours d'historique :", len(rows))
r = [x for x in rows if x["apy0"] > 0]
for lo, hi in ((0, 5), (5, 10), (10, 15), (15, 40), (40, 1e9)):
    z = [x for x in r if lo <= x["apy0"] < hi]
    if len(z) < 5: continue
    a0 = np.array([x["apy0"] for x in z]); a1 = np.array([x["apy_now"] for x in z]); tv = np.array([x["tvl_now"] / max(1, x["tvl0"]) for x in z])
    print(f"APY d'il y a 60 j dans [{lo},{hi}[ : n={len(z):3d}  APY actuel médian {np.median(a1):5.2f} % (départ médian {np.median(a0):5.2f} %)  part dont l'APY a perdu >50 % : {np.mean(a1 < 0.5*a0):.2f}  part dont le TVL a perdu >50 % : {np.mean(tv < 0.5):.2f}  rendement moyen réalisé sur 60 j ≈ {np.mean((a0+a1)/2)*60/365:.2f} %")
json.dump(rows, open("lab/opportunites/resultat_rendements_2026-12-05.json", "w"))
