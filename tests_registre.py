import math, os, random, tempfile
import pytest
from lab.registre.registre import Registre, diagnostic_invariant

def reg():
    return Registre(os.path.join(tempfile.mkdtemp(), "r.jsonl"))

def test_prouve_direct_refuse():
    with pytest.raises(PermissionError): reg().commit("x", 1, "PROUVÉ")

def test_prouve_contournement_impossible():
    r = reg()
    with pytest.raises(PermissionError):
        r.commit_prouve("x", {"m": -5}, [("m>0", lambda v: v["m"] > 0)])
    assert r.blocs == []

def test_prouve_valide():
    r = reg(); r.commit_prouve("x", {"m": 2}, [("m>0", lambda v: v["m"] > 0)])
    assert r.blocs[-1]["etat"] == "PROUVÉ" and r.verifier_chaine()

def test_chaine_alteree():
    r = reg(); r.commit("a", 1, "INCONNU"); r.commit("b", 2, "CONJECTURE")
    r.blocs[0]["val"] = 99
    assert not r.verifier_chaine()

def _e_rel(v, C=299792458.0):
    b2 = (v / C) ** 2
    r = math.sqrt(1 - b2)
    return C ** 2 * b2 / (r * (1 + r))   # (gamma-1)c^2 sans annulation numérique

def test_newton_conflit():
    C = 299792458.0
    rt = [0.5 * v ** 2 - _e_rel(v) for v in [C * (0.5 + 0.03 * i) for i in range(12)]]
    rc = [0.5 * v ** 2 - _e_rel(v) for v in [300.0 + 10 * i for i in range(12)]]  # v << c, résidu réel
    assert max(abs(x) for x in rc) < 1e-2          # le contrôle est propre (calculé, pas posé à 0)
    assert diagnostic_invariant(rt, rc, 1e-2)[0] == "CONFLIT"

def test_instrument_biaise_pas_conflit():
    random.seed(3)
    for _ in range(100):
        rt = [abs(random.gauss(0, 1)) + 0.01 for _ in range(12)]
        rc = [abs(random.gauss(0, 1)) + 0.01 for _ in range(12)]   # même instrument -> contrôle biaisé aussi
        assert diagnostic_invariant(rt, rc, 1e-3)[0] != "CONFLIT"

def test_bruit_symetrique_pas_conflit():
    random.seed(4); n = 0
    for _ in range(300):
        rt = [random.gauss(0, 1) for _ in range(12)]
        n += diagnostic_invariant(rt, [random.gauss(0, 1) for _ in range(12)], 1e-3)[0] == "CONFLIT"
    assert n == 0

def test_sans_controle_jamais_conflit():
    assert diagnostic_invariant([1.0]*12, [], 1e-3)[0] == "CONJECTURE"
