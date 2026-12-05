"""TOURNOI de 14 méthodes sur de vrais prix journaliers (Binance public, ~17 actifs dont SOL et mèmecoins SURVIVANTS).
Règles FIXÉES AVANT LECTURE (aucun réglage après coup) : paramètres conventionnels listés dans STRATS ; coût 0,20 % par unité de rotation ;
signal calculé sur les clôtures jusqu'à t-1, appliqué au rendement de t ; capital réparti à parts égales entre actifs disponibles, le reste en cash (0 %).
Test : décalage circulaire indépendant par actif (garde l'exposition et l'autocorrélation), 2000 tirages, p unilatéral sur le Sharpe.
14 méthodes -> seuil de Bonferroni 0,05/14 = 0,0036. Biais NON corrigés : survie (actifs encore cotés), un seul grand cycle 2020-2026."""
import json, math, sys, urllib.request
import numpy as np
SYMS = ["SOLUSDT","BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","DOGEUSDT","ADAUSDT","AVAXUSDT","LINKUSDT","SHIBUSDT","PEPEUSDT","WIFUSDT","BONKUSDT","JUPUSDT","JTOUSDT","PYTHUSDT","RAYUSDT"]
MEME = {"DOGEUSDT","SHIBUSDT","PEPEUSDT","WIFUSDT","BONKUSDT"}
COUT = 0.002
def klines(sym):
    out, t = [], 0
    while True:
        try:
            k = json.load(urllib.request.urlopen(urllib.request.Request(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&limit=1000&startTime={t}", headers={"User-Agent": "x"}), timeout=30))
        except Exception: return out
        if not k: break
        out += k; t = k[-1][0] + 1
        if len(k) < 1000: break
    return out
def charge():
    data = {s: klines(s) for s in SYMS}; data = {s: v for s, v in data.items() if len(v) > 400}
    d0 = min(v[0][0] for v in data.values()) // 86400000; d1 = max(v[-1][0] for v in data.values()) // 86400000
    T = d1 - d0 + 1; names = list(data); C = np.full((len(names), T), np.nan)
    for i, s in enumerate(names):
        for k in data[s]: C[i, k[0] // 86400000 - d0] = float(k[4])
    return names, C
def rend(C):
    R = np.full_like(C, np.nan); R[:, 1:] = C[:, 1:] / C[:, :-1] - 1; return R
# ---------- stratégies : retournent pos (A,T) valant la position DURANT le jour t, décidée avec les clôtures <= t-1
def par_actif(C, f):
    P = np.zeros_like(C)
    for a in range(C.shape[0]): P[a] = f(C[a])
    return P
def decal(sig):          # sig[t] connu à la clôture t -> position le jour t+1
    p = np.zeros_like(sig); p[1:] = sig[:-1]; return p
def s_hold(c): return np.ones_like(c)
def s_tsmom(c):
    s = np.zeros_like(c)
    for t in range(30, len(c)): s[t] = 1.0 if c[t] > c[t - 30] else 0.0
    return decal(s)
def s_sma(c):
    s = np.zeros_like(c)
    for t in range(50, len(c)): s[t] = 1.0 if c[t-9:t+1].mean() > c[t-49:t+1].mean() else 0.0
    return decal(s)
def s_donchian(c):
    s = np.zeros_like(c); e = 0
    for t in range(20, len(c)):
        if e == 0 and c[t] > np.nanmax(c[t-20:t]): e = 1
        elif e == 1 and c[t] < np.nanmin(c[t-10:t]): e = 0
        s[t] = e
    return decal(s)
def ret(c): r = np.full_like(c, np.nan); r[1:] = c[1:] / c[:-1] - 1; return r
def evenement(c, cond, jours):
    r = ret(c); s = np.zeros_like(c); reste = 0
    for t in range(25, len(c)):
        if reste > 0: reste -= 1
        if cond(c, r, t): reste = jours
        s[t] = 1.0 if reste > 0 else 0.0
    return decal(s)
def s_mr10(c): return evenement(c, lambda c, r, t: r[t] <= -0.10, 3)
def s_dip2(c): return evenement(c, lambda c, r, t: r[t] < -2 * np.nanstd(r[t-20:t]), 3)
def s_pump(c): return evenement(c, lambda c, r, t: r[t] >= 0.15, 3)
def s_rsi2(c):
    r = ret(c); s = np.zeros_like(c); e = 0; age = 0
    for t in range(25, len(c)):
        x = r[t-1:t+1]; up = np.nansum(np.clip(x, 0, None)); dn = np.nansum(np.clip(-x, 0, None)); rsi = 100 * up / (up + dn) if up + dn > 0 else 50
        if e == 0 and rsi < 10: e, age = 1, 0
        elif e == 1:
            age += 1
            if rsi > 60 or age >= 5: e = 0
        s[t] = e
    return decal(s)
def s_compress(c):
    r = ret(c); s = np.zeros_like(c); reste = 0
    for t in range(61, len(c)):
        if reste > 0: reste -= 1
        if np.nanstd(r[t-7:t]) < 0.5 * np.nanstd(r[t-60:t]) and c[t] > np.nanmax(c[t-7:t]): reste = 5
        s[t] = 1.0 if reste > 0 else 0.0
    return decal(s)
def s_weekend(c):
    s = np.zeros_like(c)            # jour d'index absolu : (d0 + t) ; 1970-01-01 = jeudi -> on pilote via global JOUR0
    for t in range(len(c)):
        s[t] = 1.0 if (JOUR0 + t) % 7 in (2, 3, 4) else 0.0     # samedi=2, dimanche=3, lundi=4 (jeudi=0)
    return s
def s_random(c):
    rng = np.random.default_rng(7); s = np.zeros_like(c); reste = 0
    for t in range(len(c)):
        if reste > 0: reste -= 1
        elif rng.random() < 0.05: reste = 3
        s[t] = 1.0 if reste > 0 else 0.0
    return s
def transversal(C, score, k, hold_best=True, pas=7):
    A, T = C.shape; P = np.zeros_like(C)
    for t in range(60, T, pas):
        sc = np.array([score(C[a], t) for a in range(A)]); ok = ~np.isnan(sc)
        if ok.sum() < k + 1: continue
        idx = np.where(ok)[0]; ordre = idx[np.argsort(sc[idx])]
        pick = ordre[-k:] if hold_best else ordre[:k]
        P[pick, t+1:min(t+1+pas, T)] = 1.0
    return P
mom14 = lambda c, t: c[t] / c[t-14] - 1 if not (np.isnan(c[t]) or np.isnan(c[t-14])) else np.nan
rev7 = lambda c, t: c[t] / c[t-7] - 1 if not (np.isnan(c[t]) or np.isnan(c[t-7])) else np.nan
vol30 = lambda c, t: -np.nanstd(c[t-30:t+1][1:] / c[t-30:t+1][:-1] - 1) if not np.isnan(c[t-30:t+1]).any() else np.nan
def portefeuille(P, R, M):
    n = M.sum(0); n[n == 0] = 1
    W = P * M / n
    ret_j = np.nansum(W * np.nan_to_num(R), 0)
    rot = np.abs(np.diff(W, axis=1, prepend=0.0)).sum(0)
    return ret_j - COUT * rot, W
def sharpe(x): s = x.std(); return x.mean() / s * math.sqrt(365) if s > 0 else 0.0
def tournoi(nom, names, C, sel):
    idx = [i for i, s in enumerate(names) if sel(s)]; Cc = C[idx]; R = rend(Cc); M = ~np.isnan(R); T = Cc.shape[1]
    dispo = M.sum(0) >= 3; debut = np.argmax(dispo); 
    strats = {"B0 garder (référence)": lambda: par_actif(Cc, s_hold), "S1 tendance 30 j": lambda: par_actif(Cc, s_tsmom), "S2 croisement MM 10/50": lambda: par_actif(Cc, s_sma),
      "S3 cassure 20 j (Donchian)": lambda: par_actif(Cc, s_donchian), "S4 rebond après -10 %": lambda: par_actif(Cc, s_mr10), "S5 rebond après -2σ": lambda: par_actif(Cc, s_dip2),
      "S6 RSI(2) survendu": lambda: par_actif(Cc, s_rsi2), "S7 suivre pompe +15 %": lambda: par_actif(Cc, s_pump), "S8 compression -> cassure": lambda: par_actif(Cc, s_compress),
      "S9 week-end seulement": lambda: par_actif(Cc, s_weekend), "S10 top-3 momentum 14 j": lambda: transversal(Cc, mom14, 3, True),
      "S11 flop-3 retour 7 j": lambda: transversal(Cc, rev7, 3, False), "S12 3 moins volatils": lambda: transversal(Cc, vol30, 3, True), "S13 CONTRÔLE entrées au hasard": lambda: par_actif(Cc, s_random)}
    rng = np.random.default_rng(11); lignes = []
    for nm, f in strats.items():
        P = f(); P = np.nan_to_num(P); x, W = portefeuille(P, R, M); x = x[debut:]; h = len(x) // 2
        nulles = []
        for _ in range(2000):
            Ps = np.stack([np.roll(P[a], int(rng.integers(30, T - 30))) for a in range(P.shape[0])]); xs, _ = portefeuille(Ps, R, M); nulles.append(sharpe(xs[debut:]))
        sh = sharpe(x); p = (1 + sum(v >= sh for v in nulles)) / 2001
        exp = (W.sum(0)[debut:] > 0).mean(); tr = np.abs(np.diff(P, axis=1)).sum() / P.shape[0] / (T / 365)
        lignes.append((nm, sh, x.sum(), sharpe(x[:h]), sharpe(x[h:]), exp, tr, p))
    print(f"\n===== Univers : {nom} ({len(idx)} actifs : {', '.join(names[i][:-4] for i in idx)}) ; {len(x)} jours")
    print(f"{'méthode':32s} {'Sharpe':>7s} {'log tot':>8s} {'S 1/2':>6s} {'S 2/2':>6s} {'expos':>6s} {'éch/an':>7s} {'p':>7s}")
    for l in sorted(lignes, key=lambda z: -z[1]):
        flag = "  <-- significatif (Bonferroni)" if l[7] < 0.05 / 14 and "B0" not in l[0] else ""
        print(f"{l[0]:32s} {l[1]:+7.2f} {l[2]:+8.2f} {l[3]:+6.2f} {l[4]:+6.2f} {100*l[5]:5.0f}% {l[6]:7.1f} {l[7]:7.4f}{flag}")
if __name__ == "__main__":
    names, C = charge()
    import datetime
    JOUR0 = 0
    d0 = min(0, 0)
    # jour de la semaine de l'index 0 : on le recalcule depuis la première clôture
    first = min(__import__('json').load(urllib.request.urlopen(urllib.request.Request("https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=1&startTime=0", headers={"User-Agent": "x"})))[0][0] // 86400000, 10**9)
    # on suppose axe = jours depuis le plus ancien jour des données ; calcul explicite ci-dessous
    dmin = min(klines(s)[0][0] for s in ["BTCUSDT"]) // 86400000
    JOUR0 = dmin % 7
    tournoi("grands et moyens actifs (tous)", names, C, lambda s: True)
    tournoi("mèmecoins survivants seuls", names, C, lambda s: s in MEME)
    tournoi("SOL et écosystème Solana", names, C, lambda s: s in {"SOLUSDT","JUPUSDT","JTOUSDT","PYTHUSDT","RAYUSDT","BONKUSDT","WIFUSDT"})
