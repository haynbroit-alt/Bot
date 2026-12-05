"""Compare le juge actuel (3 jalons, Bonferroni) au test séquentiel (regard chaque jour). 400 mondes, 10 paires/jour."""
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from temoin.core import juge, _monde
from temoin.sequentiel import verdict
W, J = 400, 16
def seq(paires):
    ecarts = []
    for i, (j, r, t) in enumerate(paires):          # unité = une paire ; regard après chaque paire
        ecarts.append(r - t)
        if len(ecarts) % 10 == 0:                    # lecture une fois par « jour » de 10 paires
            v = verdict(ecarts, c=1.3, min_jours=40)
            if v != "EN COURS": return v, len(ecarts)
    return "EN COURS", len(ecarts)
for nom, pr, pt in (("AUCUN ÉCART (faux verdicts)", .10, .10), ("13,1 % contre 1,8 %", .131, .018), ("13,1 % contre 6,4 %", .131, .064), ("25 % contre 6,4 %", .25, .064)):
    a = b = 0; jours = []
    for k in range(W):
        m = _monde(70000 + k, pr, pt, n=160)
        if juge(m)["verdict"] in ("DÉMONTRÉ", "RÉFUTÉ"): a += 1
        v, d = seq(m)
        if v in ("DÉMONTRÉ", "RÉFUTÉ"): b += 1; jours.append(d)
    med = sorted(jours)[len(jours)//2] if jours else None
    print(f"{nom:32s} juge actuel {100*a/W:5.1f} % | séquentiel {100*b/W:5.1f} % (paire médiane de décision : {med})")
