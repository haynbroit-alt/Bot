"""H4 (fixée avant lecture ; source des prix changée de GeckoTerminal, 183 j seulement, à Binance public, ~6 ans) : sur SOL/USDT en journalier, la stratégie « long si rendement des 30 derniers jours > 0, sinon cash » a un Sharpe net > celui de 'acheter et garder'.
Signal décalé d'un jour (aucun regard sur l'avenir), coût 0,10 % par changement de position (SOL liquide). Bootstrap par blocs de 20 j. Un seul actif, ~2,7 ans : faible puissance, c'est dit d'avance."""
import json, math, random, statistics, time, urllib.request
import sys
SYM = sys.argv[1] if len(sys.argv) > 1 else "SOLUSDT"
def klines(sym):
    out, t = [], 0
    while True:
        k = json.load(urllib.request.urlopen(urllib.request.Request(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&limit=1000&startTime={t}", headers={"User-Agent": "recherche-lecture-seule"}), timeout=30))
        if not k: break
        out += k; t = k[-1][0] + 1
        if len(k) < 1000: break
    return out
L = klines(SYM); c = [float(x[4]) for x in L]; print(SYM, len(c), "jours")
r = [math.log(c[i] / c[i - 1]) for i in range(1, len(c))]
def strat(rr, look, cout=0.001):
    pos, out, prev = 0, [], 0
    for t in range(len(rr)):
        s = 1 if t >= look and sum(rr[t - look:t]) > 0 else 0       # signal sur rendements passés strictement avant t
        out.append(s * rr[t] - cout * abs(s - prev)); prev = s
    return out
def sharpe(x): return statistics.fmean(x) / statistics.pstdev(x) * math.sqrt(365) if statistics.pstdev(x) > 0 else float("nan")
bh = r[30:]; sm = strat(r, 30)[30:]
print(f"acheter-garder : Sharpe {sharpe(bh):+.2f}, rendement log total {sum(bh):+.2f}")
print(f"TSMOM 30 j     : Sharpe {sharpe(sm):+.2f}, rendement log total {sum(sm):+.2f}")
rng = random.Random(2); n = len(bh); bl = 20; d = []
for _ in range(3000):
    idx = []
    while len(idx) < n: s = rng.randrange(n - bl); idx += range(s, s + bl)
    idx = idx[:n]; d.append(sharpe([sm[i] for i in idx]) - sharpe([bh[i] for i in idx]))
d.sort(); print(f"différence de Sharpe TSMOM - garder : {sharpe(sm)-sharpe(bh):+.2f}  IC95 bootstrap par blocs [{d[75]:+.2f}, {d[2925]:+.2f}]")
for look in (10, 20, 60, 90): print(f"  (sensibilité, non retenue comme test) fenêtre {look:3d} j : Sharpe {sharpe(strat(r, look)[90:]):+.2f} contre garder {sharpe(r[90:]):+.2f}")
