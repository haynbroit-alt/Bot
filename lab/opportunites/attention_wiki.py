"""PISTE B (donnée nouvelle) : l'ATTENTION du public précède-t-elle les prix ? Hypothèse H8 fixée d'avance : une hausse des pages vues Wikipédia d'un actif (7 j vs 28 j précédents)
prédit un rendement futur (1, 3, 7 j) différent du panier, mesuré par la corrélation de rang transversale (IC) ; découverte 60 % / holdout 40 % ; 3 essais -> Bonferroni 0,05/3.
Actifs : cryptos ayant une page Wikipédia (liste fixe écrite ici, choisie AVANT lecture : grandes capitalisations anciennes). Pages vues = API publique Wikimedia (utilisateurs, tous agents)."""
import json, sys, time, urllib.request, math
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
PAGES = {"BTC": "Bitcoin", "ETH": "Ethereum", "XRP": "Ripple_(payment_protocol)", "DOGE": "Dogecoin", "LTC": "Litecoin", "ADA": "Cardano_(blockchain_platform)", "SOL": "Solana_(blockchain_platform)",
         "BNB": "Binance_Coin", "DOT": "Polkadot_(cryptocurrency)", "LINK": "Chainlink_(blockchain)", "XLM": "Stellar_(payment_network)", "TRX": "Tron_(blockchain)", "AVAX": "Avalanche_(blockchain_platform)",
         "SHIB": "Shiba_Inu_(cryptocurrency)", "ATOM": "Cosmos_(blockchain)", "XMR": "Monero", "ETC": "Ethereum_Classic", "BCH": "Bitcoin_Cash", "NEAR": "Near_Protocol", "UNI": "Uniswap", "AAVE": "Aave", "ALGO": "Algorand", "FIL": "Filecoin", "HBAR": "Hedera_(distributed_ledger)", "TON": "Toncoin", "PEPE": "Pepe_the_Frog"}
def vues(page):
    u = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{page}/daily/20170801/20261204"
    for i in range(3):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "labo-recherche/1.0"}), timeout=30)); return {x["timestamp"][:8]: x["views"] for x in d["items"]}
        except Exception: time.sleep(2)
D, emp, d0 = L.charger(sys.argv[1]); C = D["C"]; idx = pd.to_datetime([pd.Timestamp("1970-01-01") + pd.Timedelta(days=d0 + i) for i in range(len(C))])
V = {}
for k, pg in PAGES.items():
    if k + "USDT" in C.columns:
        v = vues(pg); time.sleep(0.3)
        if v: V[k + "USDT"] = pd.Series({pd.Timestamp(a): b for a, b in v.items()})
W = pd.DataFrame(V).reindex(idx).interpolate(limit=3); W.index = C.index
print("actifs avec pages vues :", W.shape[1])
sig = (W.rolling(7).mean() / W.rolling(28).mean().shift(7)); sig2 = np.log(W.rolling(7).mean()) - np.log(W.rolling(28).mean())
O = D["O"][W.columns]; res = []; n = len(W)
valid = W.notna().sum(axis=1); first = np.where(valid >= 15)[0][0]; cut = int(first + 0.6 * (n - first))
for h in (1, 3, 7):
    y = (O.shift(-(1 + h)) / O.shift(-1) - 1)
    ic = L.ic_serie(sig2, y, pd.DataFrame(True, index=y.index, columns=y.columns), h, minimum=15)
    d = ic[(ic.index < cut - h - 1) & (ic.index >= first)]; ho = ic[ic.index >= cut]
    md, td, pd_, nd = L.test_t(d); mh, th, ph, nh = L.test_t(ho)
    print(f"h={h} j : découverte IC {md:+.4f} (t {td:+.2f}, n={nd}) | holdout IC {mh:+.4f} (t {th:+.2f}, n={nh}, p bilatéral {ph:.3f}) -> {'RÉPLIQUÉ (Bonferroni)' if np.sign(md)==np.sign(mh) and ph < 0.05/3 and pd_ < 0.05/3 else 'non confirmé'}")
