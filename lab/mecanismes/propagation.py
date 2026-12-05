"""PROPAGATION DANS UN RÉSEAU D'INFORMATION : une information qui frappe d'abord les gros actifs (BTC, ETH) met-elle un DÉLAI mesurable à atteindre les autres ?
PRÉ-ENREGISTRÉ : bougies HORAIRES Binance (spot, USDT), BTC+ETH comme « émetteurs », ~30 actifs liquides comme « récepteurs » ; 8 000 dernières heures.
Test principal (1 seul) : corrélation entre le rendement horaire moyen BTC/ETH à l'heure t et le rendement horaire des récepteurs à l'heure t+1 (retard 1 h), hors-échantillon (40 % derniers),
nul = décalage circulaire. Diagnostics : profil de retards 0..6 h ; s'il existe, est-il EXPLOITABLE ? stratégie : acheter le panier des récepteurs si émetteurs > +1 % sur l'heure, tenir 1 h, coût 0,25 %/sens ; et comparaison au hasard (mêmes heures de détention tirées au hasard).
Biais : survivants ; heure d'ouverture/clôture (on suppose exécution à l'ouverture suivante)."""
import sys, json, math, time, urllib.request
import numpy as np, pandas as pd
B = "https://data-api.binance.vision/api/v3"; H = {"User-Agent": "x"}
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))
        except Exception: time.sleep(2 + 2 * i)
t24 = get(f"{B}/ticker/24hr"); EXC = {"USDC","FDUSD","TUSD","BUSD","USDP","DAI","EUR","EURI","AEUR","USD1","XUSD","UST","USDE","PAXG","XAUT","WBTC","WBETH","BFUSD","RLUSD"}
cand = [x for x in t24 if x["symbol"].endswith("USDT") and x["symbol"][:-4] not in EXC and not x["symbol"][:-4].endswith(("UP", "DOWN", "BULL", "BEAR"))]
syms = [x["symbol"] for x in sorted(cand, key=lambda x: -float(x["quoteVolume"]))[:32]]
N = 8000; end = int(time.time() * 1000); data = {}
for s in syms:
    rows = []; t = end - N * 3600000
    while t < end:
        k = get(f"{B}/klines?symbol={s}&interval=1h&limit=1000&startTime={t}")
        if not k: break
        rows += k; t = k[-1][0] + 3600000
        if len(k) < 1000: break
    if len(rows) > 6000: data[s] = pd.Series([float(x[4]) for x in rows], index=[x[0] for x in rows]), pd.Series([float(x[1]) for x in rows], index=[x[0] for x in rows])
C = pd.DataFrame({s: v[0] for s, v in data.items()}); O = pd.DataFrame({s: v[1] for s, v in data.items()}); C = C[~C.index.duplicated()]; O = O[~O.index.duplicated()]
em = [s for s in ("BTCUSDT", "ETHUSDT") if s in C.columns]; rc = [s for s in C.columns if s not in em]
r = C.pct_change(fill_method=None); E = r[em].mean(axis=1); Rr = r[rc].mean(axis=1); out = []
def pr(s): print(s); out.append(s)
n = len(r); cut = int(0.6 * n); pr(f"{len(C.columns)} actifs, {n} heures ; émetteurs {em} ; récepteurs {len(rc)} ; hors-échantillon = {n-cut} dernières heures")
rng = np.random.default_rng(0)
def corr(a, b): m = ~(np.isnan(a) | np.isnan(b)); return float(np.corrcoef(a[m], b[m])[0, 1])
pr("profil de retard (émetteurs à t, récepteurs à t+k), hors-échantillon : " + "  ".join(f"k={k}: {corr(E.values[cut:n-k], Rr.values[cut+k:]):+.3f}" for k in range(0, 7)))
a, b = E.values[cut:n-1], Rr.values[cut+1:]; obs = corr(a, b); c = 0; M = 3000
for _ in range(M): s = int(rng.integers(50, len(a) - 50)); c += corr(np.roll(a, s), b) >= obs
p = (1 + c) / (1 + M); pr(f"TEST UNIQUE retard 1 h : rho = {obs:+.4f}, p circulaire (unilatéral +) = {p:.4f}  -> {'EXISTE' if p<0.05 else 'non démontré'}")
# exploitabilité
ope = O.shift(-1)       # exécution à l'ouverture de l'heure t+1, sortie à l'ouverture t+2 (=clôture t+1)
y = (O.shift(-2) / O.shift(-1) - 1)[rc].mean(axis=1); sig = (E > 0.01)
cost = 2 * 0.0025; g = y[sig].iloc[int(0.6*len(y[sig])):] if False else y[sig & (np.arange(n) >= cut)]
pr(f"EXPLOITABILITÉ : {int((sig & (np.arange(n) >= cut)).sum())} signaux hors-échantillon ; rendement brut moyen sur 1 h {100*g.mean():+.3f} %, net de 0,50 % de coûts aller-retour {100*(g.mean()-cost):+.3f} %")
pool = y[np.arange(n) >= cut].dropna().values; kk = len(g.dropna()); sims = [rng.choice(pool, kk, replace=False).mean() for _ in range(3000)]
pr(f"   comparaison au hasard (mêmes nombre d'heures tirées au hasard) : brut moyen {100*np.mean(sims):+.3f} % ; part des tirages >= signal : {np.mean(np.array(sims)>=g.mean()):.3f}")
pr("   (le coût de 0,50 % par aller-retour est un ordre de grandeur réaliste pour un petit compte sur marché au comptant ; sans frais maker/VIP)")
open(sys.argv[1], "w").write("\n".join(out) + "\n")
