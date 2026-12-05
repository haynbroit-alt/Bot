"""Test séquentiel « à tout moment valide » (e-processus par paris), après Waudby-Smith & Ramdas (arXiv 2010.09686).
H0 : l'écart moyen robot - témoin vaut 0. On peut regarder après CHAQUE jour sans gonfler les faux verdicts
(inégalité de Ville : P(le capital dépasse jamais 1/alpha) <= alpha sous H0).
Unité = écart moyen d'un jour, borné dans [-c, c] ; hors borne -> ValueError (pas d'écrêtage silencieux)."""
from __future__ import annotations

def _bet(passe: list[float], c: float) -> float:
    n = len(passe)
    if n == 0:
        return 0.0
    m = sum(passe) / n
    v = sum((x - m) ** 2 for x in passe) / n
    lam = m / (v + m * m + 1e-9)            # mise de type Kelly sur l'estimation passée (prévisible)
    return max(-0.9 / c, min(0.9 / c, lam))

def e_valeur(ecarts_jour: list[float], c: float = 2.0) -> dict:
    for x in ecarts_jour:
        if not (isinstance(x, (int, float)) and x == x and abs(x) <= c):
            raise ValueError(f"écart invalide ou hors borne ±{c} : {x!r}")
    kp = km = 1.0
    for i, x in enumerate(ecarts_jour):
        lam = _bet(ecarts_jour[:i], c)
        kp *= 1 + lam * x                    # parie que robot > témoin
        km *= 1 - lam * x                    # parie que robot < témoin (même mise, sens contraire)
    # mélange 1/2-1/2 des deux sens : reste un e-processus valide pour le test à deux côtés
    k = 0.5 * kp + 0.5 * km
    return {"jours": len(ecarts_jour), "e": k}

def verdict(ecarts_jour: list[float], alpha: float = 0.05, c: float = 2.0, min_jours: int = 8) -> str:
    """Peut être appelé chaque jour. Premier franchissement de 1/alpha = verdict définitif côté appelant."""
    r = e_valeur(ecarts_jour, c)
    if r["jours"] < min_jours:
        return "EN COURS"
    if r["e"] >= 1 / alpha:
        return "DÉMONTRÉ" if sum(ecarts_jour) > 0 else "RÉFUTÉ"
    return "EN COURS"
