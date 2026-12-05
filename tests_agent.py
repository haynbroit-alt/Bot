import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "agent_tokens"))
import etude as e, scientifique as sc
def test_cout():
    assert abs(e.cout_cote(20, 20000) - (0.01 + 20 / 10000)) < 1e-12
    assert e.negociable(20, 1000) and not e.negociable(20, 999) and not e.negociable(20, None)
def test_perte_totale_seulement_si_le_creneau_est_present_et_mort():
    assert e.simuler({10: 1.0, 15: None}, {10: 50000, 15: 50000}, 10, 15) == -1.0                 # présent, prix vide = mort
    assert e.simuler({10: 1.0, 15: 1.0, 20: 1.0}, {10: 50000, 15: 100, 20: 50000}, 10, 20) == -1.0  # liquidité retirée
def test_creneau_absent_n_est_pas_une_perte():
    assert e.simuler({10: 1.0}, {10: 50000}, 10, 60) is None                                        # pool trop jeune : non observé, exclu
    r = e.simuler({10: 1.0, 30: 1.0}, {10: 50000, 30: 50000}, 10, 30); assert r is not None and r > -0.1   # créneau 15,20 ratés : on continue
def test_sans_mouvement_est_negatif():
    r = e.simuler({10: 1.0, 15: 1.0}, {10: 50000, 15: 50000}, 10, 15); assert r < 0 and abs(r - (-(0.01 + 0.0008) * 2 - 0.3 / 20)) < 0.005
def test_stop_prend_le_trou():
    r = e.simuler({10: 1.0, 15: 0.5, 20: 0.1}, {10: 50000, 15: 50000, 20: 50000}, 10, 60, stop=0.2)
    assert r is None or -0.56 < r < -0.45
    r = e.simuler({10: 1.0, 15: 0.5, 20: 0.1, 60: 0.1}, {10: 50000, 15: 50000, 20: 50000, 60: 50000}, 10, 60, stop=0.2); assert -0.56 < r < -0.45
def test_non_negociable():
    assert e.simuler({10: 1.0, 15: 2.0}, {10: 300, 15: 300}, 10, 15) is None
def test_gain():
    r = e.simuler({10: 1.0, 15: 3.0}, {10: 80000, 15: 80000}, 10, 15); assert 1.8 < r < 2.0
def test_ordre_des_instants():
    assert e.simuler({10: 1.0, 15: 1.0}, {10: 50000, 15: 50000}, 10, 15, ages={10: 18, 15: 15}) is None
def test_accord_etude_scientifique_sur_chemins_aleatoires():
    rnd = random.Random(1); n_cmp = 0
    for _ in range(600):
        prix, liq, d = {}, {}, {}
        p = rnd.uniform(0.5, 2)
        for s in e.SLOTS:
            if rnd.random() < 0.2: continue                                   # créneau raté
            mort = rnd.random() < 0.05
            p *= rnd.lognormvariate(-0.02, 0.4); l = rnd.choice([500, 1500, 5000, 30000, 200000])
            prix[s] = None if mort else p; liq[s] = l; d[s] = (None if mort else p, l, float(s))
        E, X = rnd.choice([5, 10, 15, 20]), rnd.choice([30, 60, 120]); st = rnd.choice([None, 0.2, 0.35])
        a = e.simuler(prix, liq, E, X, st, ages={k: float(k) for k in prix}); b, _ = sc.net(d, E, X, st)
        assert (a is None) == (b is None), (a, b)
        if a is not None: assert abs(a - b) < 1e-9, (a, b); n_cmp += 1
    assert n_cmp > 50
def test_verificateur_bruit_ne_passe_pas():
    import numpy as np
    rng = np.random.default_rng(0); n = 5000; r = rng.standard_t(3, n) * 0.25 - 0.06; bins = rng.integers(0, 4, n); blocs = rng.integers(0, 300, n); sel = rng.choice(n, 300, replace=False)
    assert sc.critique(sc.decision(r[sel], bins[sel], blocs[sel], r, bins, 150, rng, B_min=5000))
