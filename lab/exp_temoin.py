"""Le Témoin voit-il un avantage planté ? Robot = jetons avec dérive `edge` (log, par jour) ; témoin = dérive 0.
160 paires, 10/jour, sortie 15 min. Mondes indépendants."""
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lab.marche import trajectoire, jeton
from lab.sortie import net
from temoin.core import juge
W = int(sys.argv[1]) if len(sys.argv) > 1 else 40
for edge in (0.0, 0.05, 0.10, 0.20):
    dem = ref = 0
    for w in range(W):
        r = random.Random(1000 * w + 7); paires = []
        for k in range(160):
            s = jeton(r)
            paires.append((f"j{k // 10:02d}", net(trajectoire(r, s, edge_jour=edge), 30), net(trajectoire(r, jeton(r)), 30)))
        v = juge(paires)["verdict"]; dem += v == "DÉMONTRÉ"; ref += v == "RÉFUTÉ"
    print(f"avantage planté {edge:+.2f}/jour : DÉMONTRÉ {100*dem/W:5.1f} %  RÉFUTÉ {100*ref/W:4.1f} %  ({W} mondes)")
