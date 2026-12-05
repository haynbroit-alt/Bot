"""Attaque de H4 : moitiés de période, retrait du pire krach, coûts 10x, nombre d'échanges, drawdown max."""
import json, math, statistics, urllib.request, sys
sys.path.insert(0, "lab/solana")
SYM = "SOLUSDT"
out, t = [], 0
while True:
    k = json.load(urllib.request.urlopen(urllib.request.Request(f"https://data-api.binance.vision/api/v3/klines?symbol={SYM}&interval=1d&limit=1000&startTime={t}", headers={"User-Agent": "x"}), timeout=30))
    if not k: break
    out += k; t = k[-1][0] + 1
    if len(k) < 1000: break
c = [float(x[4]) for x in out]; ts = [x[0] for x in out]
r = [math.log(c[i] / c[i - 1]) for i in range(1, len(c))]
def pos(look=30): return [1 if t >= look and sum(r[t - look:t]) > 0 else 0 for t in range(len(r))]
def run(cout, a=30, b=None):
    p = pos(); b = b or len(r); prev = p[a - 1]; x = []
    for t in range(a, b):
        x.append(p[t] * r[t] - cout * abs(p[t] - prev)); prev = p[t]
    return x
def sh(x): return statistics.fmean(x) / statistics.pstdev(x) * math.sqrt(365)
def dd(x):
    e = 0; pk = 0; m = 0
    for v in x: e += v; pk = max(pk, e); m = min(m, e - pk)
    return m
n = len(r); h = n // 2
for nom, a, b in (("1ʳᵉ moitié", 30, h), ("2ᵉ moitié ", h, n), ("tout", 30, n)):
    g = r[a:b]; s = run(0.001, a, b)
    print(f"{nom}: garder Sharpe {sh(g):+.2f} dd {dd(g):+.2f} | TSMOM Sharpe {sh(s):+.2f} dd {dd(s):+.2f}")
p = pos(); ech = sum(abs(p[i] - p[i - 1]) for i in range(31, n)); print(f"échanges : {ech} en {n/365:.1f} ans = {ech/(n/365):.1f}/an")
for c_ in (0.001, 0.005, 0.01, 0.02): print(f"coût {c_*100:.1f} % par échange : Sharpe {sh(run(c_)):+.2f}")
# retirer les 5 pires jours de 'garder' (le gain vient-il d'éviter quelques krachs ?)
pires = sorted(range(30, n), key=lambda i: r[i])[:5]
s = run(0.001); idx = [i for i in range(30, n) if i not in pires]
print("sans les 5 pires jours : garder", round(sh([r[i] for i in idx]), 2), "| TSMOM", round(sh([s[i - 30] for i in idx]), 2))
