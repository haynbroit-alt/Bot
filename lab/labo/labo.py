"""LABORATOIRE FINANCIER AUTONOME (spot, long seulement, aucun levier, aucun emprunt, aucun argent réel).
Pipeline fixé AVANT lecture des résultats :
 1. Zoo de signaux (≈35 familles : élan, retournement, volatilité, asymétrie, effet loterie MAX, volume, flux acheteur/vendeur (taker), taille moyenne des ordres,
    illiquidité, bêta, risque propre, autocorrélation, position dans la bougie, divergence prix/volume…) + combinaisons par paires (comptées dans le nombre d'essais).
 2. Cible : rendement futur ouverture(t+1) -> ouverture(t+1+h), h ∈ {1,3,7} jours (signal à la clôture de t : aucun regard dans le futur, entrée à l'ouverture suivante).
 3. DÉCOUVERTE sur les 60 % premiers jours (avec purge h+1 jours), HOLDOUT = 40 % derniers jours, non lus avant gel de la liste de candidats (empreinte sha256 écrite).
 4. Corrélation de rang (IC) par jour, échantillon non chevauchant, t à blocs, p bilatéral ; correction Benjamini-Hochberg q=10 % sur TOUS les essais.
 5. Candidats gelés -> holdout : même sens, p unilatéral < 0,05/nb_candidats (Bonferroni).
 6. Test économique des survivants : long seulement, tiers supérieur du score, rééquilibrage tous les h jours, coût 0,25 % par unité échangée (x4 en stress), contre le panier équipondéré.
 7. TÉMOINS : (a) bruit : mêmes signaux affectés à d'autres actifs (permutation de colonnes) x20 -> taux de faux positifs du pipeline ; (b) signal planté (IC 0,02/0,04) -> puissance.
Univers du jour : ≥120 jours d'historique, volume médian 30 j ≥ 1 M$."""
import json, math, sys, hashlib, time
import numpy as np, pandas as pd
COUT = 0.0025
HORIZONS = (1, 3, 7)
def phi_sf(z): return 0.5 * math.erfc(z / math.sqrt(2))
def charger(chemin):
    Z = np.load(chemin); F = Z["F"]; names = [str(x) for x in Z["names"]]
    O, Hh, L, C, V, QV, NT, TBQ = [pd.DataFrame(F[i].T, columns=names) for i in range(8)]
    return dict(O=O, H=Hh, L=L, C=C, V=V, QV=QV, NT=NT, TBQ=TBQ), hashlib.sha256(F.tobytes()).hexdigest()[:16], int(Z["d0"])
def signaux(D):
    C, H, L, QV, NT, TBQ = D["C"], D["H"], D["L"], D["QV"].replace(0, np.nan), D["NT"].replace(0, np.nan), D["TBQ"]
    r = C.pct_change(fill_method=None); m = r.mean(axis=1); S = {}
    for k in (1, 3, 7, 14, 30, 60, 90): S[f"elan{k}"] = C / C.shift(k) - 1
    S["elan_sans_semaine"] = C.shift(7) / C.shift(37) - 1
    S["vol20"] = r.rolling(20).std(); S["ratio_vol5_30"] = r.rolling(5).std() / r.rolling(30).std()
    S["asym30"] = r.rolling(30).skew(); S["kurt30"] = r.rolling(30).kurt()
    S["max30"] = r.rolling(30).max(); S["min30"] = r.rolling(30).min()
    S["dist_haut90"] = C / C.rolling(90).max() - 1; S["dist_bas90"] = C / C.rolling(90).min() - 1
    S["amplitude5"] = ((H - L) / C).rolling(5).mean()
    S["illiquidite20"] = (r.abs() / QV).rolling(20).mean()
    S["volume_5_30"] = QV.rolling(5).mean() / QV.rolling(30).mean()
    buy = TBQ / QV; S["acheteurs5"] = buy.rolling(5).mean(); S["acheteurs_chg"] = buy.rolling(5).mean() - buy.rolling(30).mean()
    S["acheteurs_30"] = buy.rolling(30).mean()
    S["nb_trades_5_30"] = NT.rolling(5).mean() / NT.rolling(30).mean()
    S["taille_ordre10"] = np.log((QV / NT).rolling(10).mean())
    S["taille_actif"] = np.log(QV.rolling(30).mean())
    beta = r.rolling(60).cov(m) / m.rolling(60).var().values[:, None]
    S["beta60"] = beta; S["risque_propre60"] = (r - beta * m.values[:, None]).rolling(60).std()
    S["autocorr1_30"] = r.rolling(30).corr(r.shift(1))
    S["part_hausse30"] = (r > 0).where(r.notna()).rolling(30).mean()
    S["position_bougie5"] = ((C - L) / (H - L)).rolling(5).mean()
    S["prix_sans_volume"] = S["elan7"].rank(axis=1, pct=True) - S["volume_5_30"].rank(axis=1, pct=True)
    S["acheteurs_x_elan"] = S["acheteurs5"].rank(axis=1, pct=True) + S["elan7"].rank(axis=1, pct=True)
    S["volume_x_vol"] = S["volume_5_30"].rank(axis=1, pct=True) * S["vol20"].rank(axis=1, pct=True)
    return {k: v.replace([np.inf, -np.inf], np.nan) for k, v in S.items()}
def cible(D, h): return D["O"].shift(-(1 + h)) / D["O"].shift(-1) - 1
def exclus(D):
    """Règle OBJECTIVE (écrite après avoir trouvé la contamination, signalée) : exclure (a) actions/ETF tokenisés = symbole en ...B listé dans les 250 derniers jours
    (SPYB, QQQB, GOOGLB, TQQQB…), (b) jetons arrimés = écart-type journalier < 0,2 %."""
    C = D["C"]; T = len(C); prem = C.notna().values.argmax(axis=0); r = C.pct_change(fill_method=None)
    ex = []
    for i, c in enumerate(C.columns):
        base = c[:-4]
        if (base.endswith("B") and prem[i] >= T - 250) or r[c].std() < 0.002: ex.append(c)
    return ex
def masque(D):
    n = D["C"].notna().cumsum(); U = (D["C"].notna() & (n >= 120) & (D["QV"].rolling(30).median() >= 1e6))
    for c in exclus(D): U[c] = False
    return U
def ic_serie(x, y, U, h, minimum=20):
    ok = U & x.notna() & y.notna(); x = x.where(ok); y = y.where(ok)
    ic = x.rank(axis=1).corrwith(y.rank(axis=1), axis=1)
    ic[ok.sum(axis=1) < minimum] = np.nan
    return ic.iloc[::h]
def test_t(ic, bloc=4):
    v = ic.dropna().values; n = len(v)
    if n < 40: return 0.0, 0.0, 1.0, n
    nb = n // bloc; b = v[:nb * bloc].reshape(nb, bloc).mean(1)
    t = b.mean() / (b.std(ddof=1) / math.sqrt(nb) + 1e-12)
    return float(v.mean()), float(t), 2 * phi_sf(abs(t)), n
def bh(pvals, q=0.10):
    p = np.array(pvals); o = np.argsort(p); m = len(p); k = np.where(p[o] <= q * (np.arange(1, m + 1) / m))[0]
    ok = np.zeros(m, bool)
    if len(k): ok[o[:k.max() + 1]] = True
    return ok
def coupe(U, h, frac=0.6):
    valid = np.where(U.sum(axis=1).values >= 20)[0]; a, b = valid[0], valid[-1]; cut = int(a + frac * (b - a))
    return cut
def pipeline(S, D, U, cible_h, nom="reel", combos=True, verbeux=True):
    res = {"tests": [], "candidats": []}; cuts = {h: coupe(U, h) for h in HORIZONS}
    stats = {}
    for h in HORIZONS:
        y = cible_h[h]; cut = cuts[h]
        for f, x in S.items():
            ic = ic_serie(x, y, U, h); idx = ic.index
            disc = ic[idx < cut - (h + 1)]; mu, t, p, n = test_t(disc)
            stats[(f, h)] = dict(f=f, h=h, mu=mu, t=t, p=p, n=n)
    if combos:
        for h in HORIZONS:
            top = sorted([k for k in stats if k[1] == h], key=lambda k: stats[k]["p"])[:8]
            for i in range(len(top)):
                for j in range(i + 1, len(top)):
                    a, b = top[i][0], top[j][0]; sa, sb = np.sign(stats[top[i]]["mu"]) or 1, np.sign(stats[top[j]]["mu"]) or 1
                    xc = sa * S[a].rank(axis=1, pct=True) + sb * S[b].rank(axis=1, pct=True)
                    ic = ic_serie(xc, cible_h[h], U, h); disc = ic[ic.index < cuts[h] - (h + 1)]; mu, t, p, n = test_t(disc)
                    S_name = f"{a}*{sa:+.0f}+{b}*{sb:+.0f}"; stats[(S_name, h)] = dict(f=S_name, h=h, mu=mu, t=t, p=p, n=n, combo=(a, sa, b, sb))
    keys = list(stats); pv = [stats[k]["p"] for k in keys]; ok = bh(pv)
    N = len(keys)
    cands = [stats[k] for k, o in zip(keys, ok) if o]
    sig = hashlib.sha256(json.dumps(sorted((c["f"], c["h"]) for c in cands)).encode()).hexdigest()[:12]
    res["N_essais"] = N; res["gel"] = sig; res["n_candidats"] = len(cands)
    # HOLDOUT (lu seulement maintenant)
    for c in cands:
        h = c["h"]
        x = S[c["f"]] if "combo" not in c else c["combo"][1] * S[c["combo"][0]].rank(axis=1, pct=True) + c["combo"][3] * S[c["combo"][2]].rank(axis=1, pct=True)
        ic = ic_serie(x, cible_h[h], U, h); ho = ic[ic.index >= cuts[h]]; mu, t, p2, n = test_t(ho)
        sens = np.sign(c["mu"]); p1 = phi_sf(sens * t)
        c.update(ho_mu=mu, ho_t=t, ho_p1=p1, ho_n=n, confirme=bool(sens * mu > 0 and p1 < 0.05 / max(1, len(cands))))
        res["candidats"].append(c)
    res["essais"] = [stats[k] for k in keys]
    return res, cuts
def economie(x, y, U, h, cut, cout=COUT, sens=1):
    """long seulement : tiers supérieur du score signé ; rendements par période de h jours (rééquilibrage tous les h jours) sur le holdout."""
    xs = (sens * x).where(U & y.notna()); n = len(xs); lignes = []
    prev_w = None; prev_b = None
    for t in range(cut, n - h - 2, h):
        row = xs.iloc[t]; ok = row.notna()
        if ok.sum() < 20: continue
        k = max(3, int(ok.sum() // 3)); sel = row[ok].nlargest(k).index
        w = pd.Series(0.0, index=row.index); w[sel] = 1.0 / k
        wb = pd.Series(0.0, index=row.index); wb[ok[ok].index] = 1.0 / ok.sum()
        yr = y.iloc[t].fillna(0.0)
        cw = cout * (np.abs(w - (prev_w if prev_w is not None else 0)).sum()); cb = cout * (np.abs(wb - (prev_b if prev_b is not None else 0)).sum())
        lignes.append((float((w * yr).sum()), float((wb * yr).sum()), cw, cb)); prev_w, prev_b = w, wb
    a = np.array(lignes)
    return a  # colonnes: brut stratégie, brut panier, coût strat, coût panier
def resume_eco(a, h, mult=1):
    ex = (a[:, 0] - a[:, 2] * mult) - (a[:, 1] - a[:, 3] * mult); n = len(ex)
    nb = n // 4; b = ex[:nb * 4].reshape(nb, 4).mean(1) if nb > 5 else ex
    rng = np.random.default_rng(3); bs = [rng.choice(b, len(b)).mean() for _ in range(4000)]; lo, hi = np.percentile(bs, [2.5, 97.5])
    an = 365 / h
    return dict(n_periodes=n, exces_par_periode=float(ex.mean()), exces_annuel=float(ex.mean() * an), ic95_annuel=[float(lo * an), float(hi * an)], part_positive=float((ex > 0).mean()),
                brut_annuel=float((a[:, 0] - a[:, 1]).mean() * an), net_strat_annuel=float((a[:, 0] - a[:, 2] * mult).mean() * an), net_panier_annuel=float((a[:, 1] - a[:, 3] * mult).mean() * an))
def temoin_bruit(S, D, U, cible_h, reps=20):
    rng = np.random.default_rng(5); out = []
    for r in range(reps):
        perm = rng.permutation(S[next(iter(S))].shape[1]); Sn = {k: v.iloc[:, perm].set_axis(v.columns, axis=1) for k, v in S.items()}
        res, _ = pipeline(Sn, D, U, cible_h, combos=False)
        out.append((res["n_candidats"], sum(c["confirme"] for c in res["candidats"]), res["N_essais"]))
    return out
def temoin_plante(U, cible_h, h=7):
    rng = np.random.default_rng(9); y = cible_h[h]; out = []
    z = y.where(U).rank(axis=1, pct=True); z = (z.sub(z.mean(axis=1), axis=0)).div(z.std(axis=1), axis=0)
    cut = coupe(U, h)
    for a in (0.02, 0.04):
        for rep in range(3):
            x = a * z + math.sqrt(1 - a * a) * pd.DataFrame(rng.standard_normal(z.shape), index=z.index, columns=z.columns)
            ic = ic_serie(x, y, U, h); d = ic[ic.index < cut - (h + 1)]; ho = ic[ic.index >= cut]
            out.append((a, test_t(d)[2], test_t(ho)[2]))
    return out
def main(chemin, sortie):
    t0 = time.time(); D, emp, d0 = charger(chemin); U = masque(D); S = signaux(D); cible_h = {h: cible(D, h) for h in HORIZONS}
    print("exclus (tokenisés/arrimés):", exclus(D))
    print(f"données: {D['C'].shape[1]} actifs, {D['C'].shape[0]} jours, empreinte {emp}, jour0 {d0}; univers médian {int(U.sum(axis=1).median())} actifs; signaux {len(S)}", flush=True)
    res, cuts = pipeline(S, D, U, cible_h)
    print(f"\nESSAIS: {res['N_essais']} (singles {len(S)*len(HORIZONS)} + combinaisons) ; candidats BH(10 %) en découverte: {res['n_candidats']} ; gel {res['gel']}", flush=True)
    out = dict(empreinte=emp, N_essais=res["N_essais"], gel=res["gel"], candidats=[], temoin_bruit=None, temoin_plante=None)
    conf = []
    for c in sorted(res["candidats"], key=lambda c: c["p"]):
        print(f"  {c['f'][:60]:60s} h={c['h']}  découverte IC {c['mu']:+.4f} (p {c['p']:.1e}) | holdout IC {c['ho_mu']:+.4f} p1 {c['ho_p1']:.3f} -> {'CONFIRMÉ' if c['confirme'] else 'non confirmé'}", flush=True)
        entry = {k: (v if not isinstance(v, (np.floating, np.integer, np.bool_)) else v.item()) for k, v in c.items() if k != "combo"}
        if c["confirme"]:
            h = c["h"]; sens = np.sign(c["mu"])
            x = S[c["f"]] if "combo" not in c else c["combo"][1] * S[c["combo"][0]].rank(axis=1, pct=True) + c["combo"][3] * S[c["combo"][2]].rank(axis=1, pct=True)
            a = economie(x, cible_h[h], U, h, cuts[h], sens=sens)
            entry["eco_x1"] = resume_eco(a, h, 1); entry["eco_x4"] = resume_eco(a, h, 4)
            e1, e4 = entry["eco_x1"], entry["eco_x4"]
            print(f"      ÉCONOMIE (long seul, tiers supérieur, vs panier) : excès net/an {e1['exces_annuel']:+.1%} IC95 [{e1['ic95_annuel'][0]:+.1%};{e1['ic95_annuel'][1]:+.1%}] ; coût x4: {e4['exces_annuel']:+.1%} ; brut {e1['brut_annuel']:+.1%} ; période n={e1['n_periodes']}", flush=True)
        out["candidats"].append(entry)
    tb = temoin_bruit(S, D, U, cible_h); out["temoin_bruit"] = tb
    print(f"\nTÉMOIN BRUIT (20 répétitions, {tb[0][2]} essais chacune): candidats en découverte moyenne {np.mean([x[0] for x in tb]):.2f} ; CONFIRMÉS au holdout moyenne {np.mean([x[1] for x in tb]):.2f} (max {max(x[1] for x in tb)})", flush=True)
    tp = temoin_plante(U, cible_h); out["temoin_plante"] = tp
    for a, pd_, ph in tp: print(f"TÉMOIN PLANTÉ IC={a}: p découverte {pd_:.3f} ; p holdout {ph:.3f}")
    json.dump(out, open(sortie, "w"), indent=1, default=float)
    print(f"durée {time.time()-t0:.0f} s")
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
