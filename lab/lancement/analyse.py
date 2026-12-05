"""Achat à création+5 min au prix de clôture de la bougie, revente à +15 min/+1 h/+2 h (ou valeur 0 si plus de bougie = pool mort),
coût aller-retour supposé 3 % (pools minces, voir README). Compare : tous / liquidité initiale >= 25 k$. Témoin : même règle décalée de +60 min.
Hypothèse fixée d'avance H5 : l'espérance nette après coût est > 0 pour au moins un horizon (Bonferroni 0,05/3)."""
import json, sys, numpy as np
D = json.load(open(sys.argv[1])); COUT = 0.03
def prix(o, t):
    b = [x for x in o["bougies"] if x[0] <= t]
    return b[-1][4] if b else None
def rend(o, dec, h):
    t_in = o["cree"] + dec * 60; t_out = t_in + h * 60
    if not o["bougies"] or o["bougies"][-1][0] < t_out - 120: return None   # pas assez de recul
    p0 = prix(o, t_in); p1 = prix(o, t_out)
    if not p0 or p0 <= 0 or p1 is None: return None
    return p1 / p0 - 1 - COUT
rng = np.random.default_rng(1)
for nom, f in (("tous", lambda o: True), ("liq initiale >= 25 k$", lambda o: o["liq0"] >= 25000)):
    S = [o for o in D if f(o)]
    for h in (15, 60, 120):
        r = np.array([x for x in (rend(o, 5, h) for o in S) if x is not None]); t = np.array([x for x in (rend(o, 65, h) for o in S) if x is not None])
        if len(r) < 10: print(nom, h, "n trop faible", len(r)); continue
        bs = [rng.choice(r, len(r)).mean() for _ in range(5000)]; lo, hi = np.percentile(bs, [2.5, 97.5])
        print(f"{nom:24s} sortie +{h:3d} min  n={len(r):3d}  espérance nette {r.mean():+.3f} IC95 [{lo:+.3f};{hi:+.3f}]  médiane {np.median(r):+.3f}  part >0 {np.mean(r>0):.2f}  sans meilleur {np.sort(r)[:-1].mean():+.3f}  | témoin décalé +60 min: {t.mean() if len(t) else float('nan'):+.3f} (n={len(t)})")
