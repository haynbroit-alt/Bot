import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "agent_tokens"))
import etude as e
def test_cout():
    assert abs(e.cout_cote(20, 20000) - (0.01 + 20 / 10000)) < 1e-12
    assert e.negociable(20, 60) and not e.negociable(20, 59.9) and not e.negociable(20, None)
def test_perte_totale():
    assert e.simuler({10: 1.0, 15: None}, {10: 50000, 15: 50000}, 10, 60) == -1.0
    assert e.simuler({10: 1.0, 15: 1.0, 20: 1.0}, {10: 50000, 15: 100, 20: 50000}, 10, 60) == -1.0
def test_sans_mouvement_est_negatif():
    r = e.simuler({10: 1.0, 15: 1.0}, {10: 50000, 15: 50000}, 10, 15); assert r < 0 and abs(r - (-(0.01 + 0.0008) * 2 - 0.3 / 20)) < 0.005
def test_stop_prend_le_trou():
    r = e.simuler({10: 1.0, 15: 0.5, 20: 0.1}, {10: 50000, 15: 50000, 20: 50000}, 10, 60, stop=0.2)   # le stop se déclenche à 15 min au prix 0.5, pas à -20 %
    assert -0.56 < r < -0.45
def test_non_negociable():
    assert e.simuler({10: 1.0, 15: 2.0}, {10: 30, 15: 30}, 10, 15) is None
def test_gain():
    r = e.simuler({10: 1.0, 15: 3.0}, {10: 80000, 15: 80000}, 10, 15); assert 1.8 < r < 2.0
