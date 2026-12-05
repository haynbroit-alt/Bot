"""Analyse sur vrais prix (bougies 1 min, GeckoTerminal). Règles du rapport : stop x0,6 ; 50 % vendus à x2 ; sortie au temps à H ; frais 3 %.
Entrées simulées toutes les 30 min dans chaque série (AUCUN signal : base 'au hasard'). Contrôle toutes les k minutes, sur les clôtures.
Biais connus : pools choisis APRÈS coup (tendance/nouveaux) -> survie ; fenêtre ~16 h ; entrées d'une même série corrélées -> IC par pool."""
import json, random, statistics, sys
FRAIS, STOP, TP, PART = 0.03, 0.6, 2.0, 0.5
def grille(b):
    pas = {x[0]: x[4] for x in b if x[4] > 0}
    t0, t1 = min(pas), max(pas); p, out = None, []
    for t in range(t0, t1 + 60, 60):
        p = pas.get(t, p)
        if p: out.append(p)
    return out
def net(px, e, H, k):
    ent = px[e]; reste, cash = 1.0, 0.0; stopped = False; sortie = None
    for t in range(e + k, min(e + H, len(px) - 1) + 1, k):
        r = px[t] / ent
        if reste == 1.0 and r >= TP: cash += PART * r; reste -= PART
        if r <= STOP: cash += reste * r; reste = 0; stopped = True; sortie = r; break
    if reste > 0: cash += reste * px[min(e + H, len(px) - 1)] / ent
    return cash - 1 - FRAIS, stopped, sortie
d = json.load(open(sys.argv[1])); H = int(sys.argv[2]) if len(sys.argv) > 2 else 480
series = {a: grille(v["bougies"]) for a, v in d.items()}
series = {a: s for a, s in series.items() if len(s) > H + 60}
print(f"{len(series)} séries utilisables sur {len(d)} ; horizon {H} min")
K = (1, 5, 15)
par_pool = {a: {k: [] for k in K} for a in series}; stops = {k: [] for k in K}; x2 = tot = 0; rapides = 0; nstop = 0
for a, px in series.items():
    for e in range(0, len(px) - H - 1, 30):
        tot += 1
        if max(px[e:e + H + 1]) / px[e] >= TP: x2 += 1
        for k in K:
            n, s, so = net(px, e, H, k); par_pool[a][k].append(n)
            if s: stops[k].append(so)
        n1, s1, so1 = net(px, e, H, 1)
        if s1:
            nstop += 1
            ent = px[e]; t_stop = next(t for t in range(e + 1, e + H + 1) if px[t] / ent <= STOP)
            t_080 = max([t for t in range(e, t_stop) if px[t] / ent >= 0.8] or [e])
            if t_stop - t_080 < 15: rapides += 1
print(f"entrées simulées : {tot} | x2 atteint (clôtures) : {100*x2/tot:.1f} % | stop touché (contrôle 1 min) : {100*nstop/tot:.1f} %")
print(f"parmi les stops : chute de x0,8 à x0,6 en moins de 15 min : {100*rapides/max(nstop,1):.0f} %")
for k in K:
    s = stops[k]
    print(f"contrôle {k:2d} min : sortie moyenne quand stop touché = x{statistics.fmean(s):.3f}" if s else f"contrôle {k} min: aucun stop")
def boot(f, n=3000):
    r = random.Random(3); pools = list(series); v = []
    for _ in range(n):
        ch = [r.choice(pools) for _ in pools]
        v.append(f(ch))
    v.sort(); return v[int(.025 * n)], v[int(.975 * n)]
def moy(ch, k): 
    x = [y for a in ch for y in par_pool[a][k]]; return statistics.fmean(x)
for k in K:
    m = moy(list(series), k); lo, hi = boot(lambda ch, k=k: moy(ch, k))
    print(f"espérance nette contrôle {k:2d} min : {m:+.4f}  IC95 (par pool) [{lo:+.4f}, {hi:+.4f}]")
for k in (5, 15):
    dd = lambda ch, k=k: moy(ch, 1) - moy(ch, k)
    lo, hi = boot(dd); print(f"gain de la surveillance 1 min vs {k:2d} min : {dd(list(series)):+.4f}  IC95 [{lo:+.4f}, {hi:+.4f}]")
