"""Registre épistémique chaîné (inspiré d'ANT, corrigé).

Corrections par rapport au prototype reçu :
1. PROUVÉ n'est plus un booléen contournable : commit_prouve() RECALCULE les
   vérifications au moment de l'écriture (invariants + tests adversariaux).
   Une valeur qui ne passe pas est refusée, quel que soit l'appelant.
2. CONFLIT ne se déclenche plus sur un simple biais de même signe : il exige
   un test binomial significatif ET des mesures de contrôle (régime où la loi
   est connue vraie) sans biais. Sinon -> INSTRUMENT_SUSPECT (état CONJECTURE).
Limite honnête : quiconque peut réécrire tout le fichier ET recalculer la chaîne
peut tricher. On ancre donc la tête de chaîne dans git (commit) et dans les rapports.
"""
import hashlib, json, math, os, time

ETATS = ("INCONNU", "CONJECTURE", "PROUVÉ", "CONFLIT")


def _h(prev, addr, val, etat, src, note):
    p = json.dumps({"prev": prev, "addr": addr, "val": val, "etat": etat, "src": src, "note": note},
                   sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(p.encode()).hexdigest()


class Registre:
    def __init__(self, chemin):
        self.chemin = chemin
        self.blocs = []
        if os.path.exists(chemin):
            with open(chemin, encoding="utf8") as f:
                self.blocs = [json.loads(l) for l in f if l.strip()]

    @property
    def tete(self):
        return self.blocs[-1]["hash"] if self.blocs else "0" * 64

    def _ecrire(self, addr, val, etat, src, note):
        assert etat in ETATS
        b = {"addr": addr, "val": val, "etat": etat, "src": src, "note": note,
             "ts": time.time(), "prev": self.tete}
        b["hash"] = _h(b["prev"], addr, val, etat, src, note)
        self.blocs.append(b)
        with open(self.chemin, "a", encoding="utf8") as f:
            f.write(json.dumps(b, ensure_ascii=False, default=str) + "\n")
        return b

    def commit(self, addr, val, etat, src="", note=""):
        """Écriture libre pour INCONNU / CONJECTURE / CONFLIT. PROUVÉ est refusé ici."""
        if etat == "PROUVÉ":
            raise PermissionError("PROUVÉ : utiliser commit_prouve() (vérifications recalculées).")
        return self._ecrire(addr, val, etat, src, note)

    def commit_prouve(self, addr, val, verifs, src="", note=""):
        """verifs : liste de (nom, fonction(val)->bool). Toutes sont REJOUÉES ici."""
        echecs = [n for n, f in verifs if not _sur(f, val)]
        if echecs:
            raise PermissionError(f"PROUVÉ refusé, vérifications échouées : {echecs}")
        return self._ecrire(addr, val, "PROUVÉ", src, note + f" | vérifs rejouées: {[n for n,_ in verifs]}")

    def verifier_chaine(self):
        prev = "0" * 64
        for b in self.blocs:
            if b["prev"] != prev or _h(prev, b["addr"], b["val"], b["etat"], b["src"], b["note"]) != b["hash"]:
                return False
            prev = b["hash"]
        return True


def _sur(f, val):
    try:
        return bool(f(val))
    except Exception:
        return False


# ---- Détecteur de CONFLIT corrigé -------------------------------------------
def _p_binom_deux_cotes(k, n):
    """P(|S| >= observé) sous H0 : signe équiprobable."""
    tot = 0.0
    for i in range(n + 1):
        if abs(2 * i - n) >= abs(2 * k - n):
            tot += math.comb(n, i) * 0.5 ** n
    return min(1.0, tot)


def diagnostic_invariant(residus_test, residus_controle, tol, alpha=0.001, min_n=10):
    """Retourne (etat, raison).
    residus_test    : résidus de la loi sur le régime à tester
    residus_controle: résidus sur un régime où la loi est supposée vraie (calibration)
    """
    def biais(res):
        s = [r for r in res if abs(r) > tol]
        if len(s) < min_n:
            return None
        k = sum(1 for r in s if r > 0)
        return _p_binom_deux_cotes(k, len(s)), len(s)

    bt = biais(residus_test)
    if bt is None:
        return "INCONNU", "pas assez de mesures hors tolérance"
    if bt[0] > alpha:
        return "CONJECTURE", f"pas de biais significatif (p={bt[0]:.3g})"
    if not residus_controle:
        return "CONJECTURE", "biais, mais aucun contrôle fourni : instrument suspect, pas de CONFLIT"
    bc = biais(residus_controle)
    if bc is not None and bc[0] <= alpha:
        return "CONJECTURE", f"INSTRUMENT_SUSPECT : le contrôle est aussi biaisé (p={bc[0]:.3g})"
    return "CONFLIT", f"biais significatif (p={bt[0]:.3g}) alors que le contrôle est propre"
