"""Expérience B2 : la sentinelle (30 s) vaut-elle mieux qu'un cycle de 15 min ? Mêmes trajectoires pour tous."""
import random, statistics, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lab.marche import trajectoire, jeton
from lab.sortie import net
from temoin.expectancy import resume
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
for p_rug in (0.0, 0.03):
    r = random.Random(11); res = {1: [], 2: [], 10: [], 30: []}     # pas de contrôle : 30 s, 1 min, 5 min, 15 min
    for _ in range(N):
        tr = trajectoire(r, jeton(r), p_rug=p_rug)
        for k in res: res[k].append(net(tr, k))
    print(f"-- p_rug = {p_rug:.0%}/jour, {N} trajectoires, aucun avantage planté")
    for k, nom in ((1, "30 s"), (2, "1 min"), (10, "5 min"), (30, "15 min")):
        s = resume(res[k], stop_seuil=-0.35)
        d = [a - b for a, b in zip(res[1], res[k])]
        print(f"  contrôle {nom:7s}: espérance {s['esperance']:+.4f}  IC95 {s['ic95']}  écart vs 30 s : {statistics.fmean(d):+.4f}")
