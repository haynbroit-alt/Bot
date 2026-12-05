"""Espérance nette par trade (critère honnête de B1), avec intervalle de confiance par bootstrap.
Entrée : résultats nets par trade, en unités de mise (ex. +0.97 = x2 moins 3 % de frais ; -0.23 = stop + frais)."""
from __future__ import annotations
import random, statistics

def resume(res: list[float], stop_seuil: float = -0.35, n_boot: int = 5000, graine: int = 1) -> dict:
    if len(res) < 2:
        raise ValueError("au moins 2 trades")
    rng = random.Random(graine)
    moy = statistics.fmean(res)
    boots = sorted(statistics.fmean(rng.choices(res, k=len(res))) for _ in range(n_boot))
    tri = sorted(res, reverse=True)
    return {"n": len(res), "esperance": round(moy, 4),
            "ic95": (round(boots[int(.025 * n_boot)], 4), round(boots[int(.975 * n_boot)], 4)),
            "sans_meilleur_trade": round(sum(tri[1:]) / (len(res) - 1), 4),
            "part_stops": round(sum(x <= stop_seuil for x in res) / len(res), 3),
            "mediane": round(statistics.median(res), 4),
            "gagne": bool(boots[int(.025 * n_boot)] > 0)}   # vrai seulement si TOUT l'intervalle est > 0
