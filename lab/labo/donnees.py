"""Entrepôt de données : bougies journalières Binance (public, spot, USDT) des ~150 paires les plus échangées, hors stablecoins et jetons à levier.
Champs : open, high, low, close, volume, quote_volume, trades, taker_buy_quote. Sortie .npz (hors dépôt) + empreinte sha256 écrite dans les résultats.
Biais connu : liste = paires cotées AUJOURD'HUI (survivantes)."""
import json, sys, time, hashlib, urllib.request
import numpy as np
B = "https://data-api.binance.vision/api/v3"
H = {"User-Agent": "x"}
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))
        except Exception: time.sleep(2 + 2 * i)
    return None
STABLES = {"USDC","FDUSD","TUSD","BUSD","USDP","DAI","EUR","EURI","AEUR","USD1","XUSD","UST","USDE","PAXG","XAUT","WBTC","WBETH","BFUSD","RLUSD"}
def univers(n=150):
    t = get(f"{B}/ticker/24hr")
    L = []
    for x in t:
        s = x["symbol"]
        if not s.endswith("USDT"): continue
        b = s[:-4]
        if b in STABLES or b.endswith(("UP", "DOWN", "BULL", "BEAR")): continue
        L.append((float(x["quoteVolume"]), s))
    return [s for _, s in sorted(L, reverse=True)[:n]]
def klines(s):
    out, t = [], 0
    while True:
        k = get(f"{B}/klines?symbol={s}&interval=1d&limit=1000&startTime={t}")
        if not k: break
        out += k; t = k[-1][0] + 1
        if len(k) < 1000: break
    return out
def construire(chemin, n=150):
    syms = univers(n); data = {}
    for s in syms:
        k = klines(s)
        if len(k) > 120: data[s] = k
    names = list(data); d0 = min(v[0][0] for v in data.values()) // 86400000; d1 = max(v[-1][0] for v in data.values()) // 86400000
    T = d1 - d0 + 1; A = len(names); F = np.full((8, A, T), np.nan)
    for i, s in enumerate(names):
        for k in data[s]:
            j = k[0] // 86400000 - d0
            F[:, i, j] = [float(k[1]), float(k[2]), float(k[3]), float(k[4]), float(k[5]), float(k[7]), float(k[8]), float(k[10])]
    np.savez_compressed(chemin, F=F, names=np.array(names), d0=d0)
    return hashlib.sha256(F.tobytes()).hexdigest()[:16]
if __name__ == "__main__":
    print("empreinte", construire(sys.argv[1]), file=sys.stderr)
