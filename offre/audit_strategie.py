"""AUDIT INDÉPENDANT D'UNE STRATÉGIE : prend la série de rendements PAR PÉRIODE (déjà nets de frais) d'une stratégie et dit, honnêtement, si elle résiste.
Usage : python3 audit_strategie.py rendements.csv --col ret --periodes-par-an 365 --essais 20 [--sortie rapport.md] ;  python3 audit_strategie.py autotest
Tests : IC par bootstrap en blocs, Sharpe déflaté (Bailey & López de Prado, tient compte du nombre d'essais), dépendance aux meilleurs jours, stabilité par tiers, pire chute, nul par mélange de signes.
Verdict : RÉSISTE (tous les tests passent) / FRAGILE (au moins un échec) / INSUFFISANT (< 100 périodes). Jamais une promesse de gain futur."""
import sys, math, argparse
import numpy as np, pandas as pd
N = lambda z: 0.5 * math.erfc(-z / math.sqrt(2))
def ppf(p):                                       # inverse de la loi normale (Acklam simplifié par dichotomie)
    lo, hi = -10.0, 10.0
    for _ in range(80):
        m = (lo + hi) / 2; lo, hi = (m, hi) if N(m) < p else (lo, m)
    return (lo + hi) / 2
def auditer(r, ppa=365, essais=1, graine=0):
    r = np.asarray(r, float); r = r[~np.isnan(r)]; n = len(r); rng = np.random.default_rng(graine); o = {"n": n}
    if n < 100: return dict(verdict="INSUFFISANT", raison=f"{n} périodes < 100", **o)
    mu, sd = r.mean(), r.std(ddof=1); sr = mu / sd; sk = float(pd.Series(r).skew()); ku = float(pd.Series(r).kurt()) + 3
    o.update(rendement_annualise=mu * ppa, sharpe_annualise=sr * math.sqrt(ppa), skew=sk, kurtosis=ku)
    b = 10; nb = n // b; blocs = r[:nb * b].reshape(nb, b).mean(1); idx = rng.integers(0, nb, (5000, nb)); bs = blocs[idx].mean(1); lo = float(np.quantile(bs, 0.025)); o["ic95_moyenne_bas"] = lo * ppa
    g = 0.5772156649; sr0 = math.sqrt(1 / n) * ((1 - g) * ppf(1 - 1 / max(essais, 2)) + g * ppf(1 - 1 / (max(essais, 2) * math.e))) if essais > 1 else 0.0
    den = math.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr ** 2)); dsr = N((sr - sr0) * math.sqrt(n - 1) / den); o.update(sharpe_deflate_proba=dsr, sharpe_seuil_essais=sr0 * math.sqrt(ppa))
    s = np.sort(r); o["sans_5_meilleurs"] = float(s[:-5].mean() * ppa); tiers = np.array_split(r, 3); o["moyenne_par_tiers"] = [float(t.mean() * ppa) for t in tiers]
    c = np.cumprod(1 + r); o["pire_chute"] = float((c / np.maximum.accumulate(c) - 1).min())
    M = 4000; null = [(rng.choice([-1, 1], n) * np.abs(r)).mean() for _ in range(M)]; o["p_signes_aleatoires"] = (1 + sum(x >= mu for x in null)) / (1 + M)
    ech = []
    if lo <= 0: ech.append("l'intervalle de confiance (blocs) inclut 0 ou moins")
    if dsr < 0.95: ech.append(f"Sharpe déflaté {dsr:.2f} < 0,95 (avec {essais} essais déclarés)")
    if o["sans_5_meilleurs"] <= 0: ech.append("espérance ≤ 0 sans les 5 meilleures périodes")
    if any(t <= 0 for t in o["moyenne_par_tiers"]): ech.append("un tiers chronologique a une espérance ≤ 0")
    o["echecs"] = ech; o["verdict"] = "RÉSISTE AUX TESTS STATISTIQUES (ce n'est pas une preuve de gain futur ; validation prospective requise)" if not ech else "FRAGILE"; return o
def autotest():
    rng = np.random.default_rng(1); out = {}
    for nom, edge in (("bruit pur", 0.0), ("signal planté faible (+0,15 %/jour)", 0.0015), ("signal planté fort (+0,5 %/jour)", 0.005)):
        v = [auditer(rng.standard_t(4, 1500) * 0.02 + edge, 365, 20, graine=i)["verdict"].split()[0] for i in range(10)]
        out[nom] = {k: v.count(k) for k in set(v)}
    return out
if __name__ == "__main__":
    if sys.argv[1] == "autotest": print(autotest()); sys.exit()
    ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--col", default="ret"); ap.add_argument("--periodes-par-an", type=int, default=365); ap.add_argument("--essais", type=int, default=1); ap.add_argument("--sortie"); a = ap.parse_args()
    o = auditer(pd.read_csv(a.csv)[a.col].values, a.periodes_par_an, a.essais)
    f = lambda x: f"{100*x:+.1f} %"; L = [f"# Audit indépendant\n\n**Verdict : {o['verdict']}**\n", f"- Périodes : {o['n']}"]
    if "rendement_annualise" in o:
        L += [f"- Rendement annualisé (net déclaré) : {f(o['rendement_annualise'])} ; Sharpe annualisé : {o['sharpe_annualise']:.2f}", f"- Borne basse IC 95 % (blocs de 10) du rendement annualisé : {f(o['ic95_moyenne_bas'])}",
              f"- Sharpe déflaté (probabilité que le vrai Sharpe > celui du meilleur de {a.essais} essais au hasard) : {o['sharpe_deflate_proba']:.2f}", f"- Sans les 5 meilleures périodes : {f(o['sans_5_meilleurs'])}",
              f"- Par tiers chronologiques : {', '.join(f(t) for t in o['moyenne_par_tiers'])} ; pire chute : {f(o['pire_chute'])}", f"- p (signes aléatoires) : {o['p_signes_aleatoires']:.4f}"]
        L += ["", "## Points d'échec" if o["echecs"] else "## Aucun échec détecté"] + [f"- {e}" for e in o["echecs"]]
    L += ["", "*Limites : cet audit juge la série fournie ; il ne détecte pas les biais de construction (survivants, regard vers l'avenir, coûts sous-estimés). Aucune garantie de gain futur.*"]
    t = "\n".join(L); print(t); open(a.sortie, "w").write(t + "\n") if a.sortie else None
