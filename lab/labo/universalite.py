"""UNIVERSALITÉ DES SCHÉMAS : un schéma d'événement (chute, pompe, pic de volume, cassure…) laisse-t-il la MÊME trace dans le rendement futur sur beaucoup d'actifs ?
Étude d'événements : signal à la clôture t, entrée à l'ouverture t+1, sortie h jours après ; excès = rendement de l'actif - rendement du panier équipondéré le même jour (retire le marché).
Universalité = part des actifs (>= 8 événements) dont l'excès moyen a le signe du pool ; test des signes + bootstrap par actifs (la vraie unité indépendante) ; découverte (60 % premiers jours) puis holdout.
30 essais (10 schémas x 3 horizons) -> Bonferroni 0,05/30. Coût aller-retour 0,5 % retiré en net. Classes : crypto / actions-ETF tokenisés (≈ 6 mois seulement)."""
import sys, json, math
import numpy as np, pandas as pd
sys.path.insert(0, "lab/labo"); import labo as L
D, emp, d0 = L.charger(sys.argv[1]); excl = set(L.exclus(D)); C, O, H, Lw, QV = D["C"], D["O"], D["H"], D["L"], D["QV"]
r = C.pct_change(fill_method=None); vol30 = r.rolling(30).std(); vol5 = r.rolling(5).std()
EV = {"chute_10": r <= -0.10, "chute_20": r <= -0.20, "pompe_15": r >= 0.15, "volume_x3": QV >= 3 * QV.rolling(30).median(), "cassure_20j": C >= C.rolling(20).max(),
      "3_baisses": (r < 0) & (r.shift(1) < 0) & (r.shift(2) < 0), "5_baisses_sur_7": (r < 0).rolling(7).sum() >= 5, "bas_90j": C <= C.rolling(90).min() * 1.10,
      "compression": (vol5 < 0.5 * vol30), "grande_amplitude": ((H - Lw) / C) >= 3 * ((H - Lw) / C).rolling(30).mean()}
n = len(C); cut = int(0.6 * n); phi = L.phi_sf
tok = [c for c in C.columns if c in excl and c != "UUSDT"]; cry = [c for c in C.columns if c not in excl]
def fwd(h): return O.shift(-(1 + h)) / O.shift(-1) - 1
res = []
for h in (1, 3, 7):
    y = fwd(h); ex = y.sub(y.mean(axis=1), axis=0)          # excès sur le panier du jour
    for nom, E in EV.items():
        row = dict(schema=nom, h=h)
        for classe, cols in (("crypto", cry), ("tokenises", tok)):
            for per, sl in (("decouverte", slice(0, cut)), ("holdout", slice(cut, n))):
                E2 = E[cols].iloc[sl].fillna(False); X = ex[cols].iloc[sl]; X = X - X.mean()   # retire la dérive PROPRE de chaque actif (sinon on mesure « actifs faibles », pas le schéma)
                per_actif = []
                for c in cols:
                    m = E2[c].values & X[c].notna().values
                    idx = np.where(m)[0][::max(1, h)]          # événements non chevauchants
                    if len(idx) >= 8: per_actif.append(float(X[c].values[idx].mean()))
                a = np.array(per_actif)
                if len(a) < 5: row[f"{classe}_{per}"] = None; continue
                rng = np.random.default_rng(1); bs = np.array([rng.choice(a, len(a)).mean() for _ in range(3000)])
                pos = int((a > 0).sum()); p_signe = 2 * min(1.0, sum(math.comb(len(a), k) for k in range(max(pos, len(a) - pos), len(a) + 1)) / 2 ** len(a))
                row[f"{classe}_{per}"] = dict(n_actifs=len(a), moy=float(a.mean()), part_pos=pos / len(a), lo=float(np.quantile(bs, 0.025 / 30)), hi=float(np.quantile(bs, 1 - 0.025 / 30)), p_signe=float(p_signe))
        res.append(row)
json.dump(res, open("lab/labo/resultat_universalite_2026-12-05.json", "w"), indent=1, default=float)
print(f"crypto {len(cry)} actifs ; tokenisés {len(tok)} ; coût aller-retour 0,5 % à retirer (net = moy - 0,005)")
print(f"{'schéma':18s} h | CRYPTO découverte (moy, %actifs>0) -> holdout (moy, %>0, IC Bonf.) | ACTIONS/ETF tokenisés (moy, %>0)")
for x in sorted(res, key=lambda z: -abs((z["crypto_decouverte"] or {"moy": 0})["moy"])):
    d, ho, t = x["crypto_decouverte"], x["crypto_holdout"], x["tokenises_holdout"] or x["tokenises_decouverte"]
    if not d or not ho: continue
    same = np.sign(d["moy"]) == np.sign(ho["moy"]); flag = "RÉPLIQUÉ" if same and ho["lo"] * ho["hi"] > 0 and np.sign(ho["lo"]) == np.sign(d["moy"]) else ""
    print(f"{x['schema']:18s} {x['h']} | {d['moy']:+.2%} {d['part_pos']:.0%} -> {ho['moy']:+.2%} {ho['part_pos']:.0%} [{ho['lo']:+.2%};{ho['hi']:+.2%}] {flag:9s}| {('%+.2f%% %d%% (n=%d)' % (100*t['moy'], 100*t['part_pos'], t['n_actifs'])) if t else 'n/a'}")
