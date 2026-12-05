"""Soufflerie : faux marché de mèmecoins, pas de 30 s, 24 h. Hypothèses explicites (modèle, PAS la réalité) :
- volatilité horaire sigma_h tirée par jeton (log-normale autour de 12 %), sans tendance (martingale) + `edge` journalier optionnel planté ;
- sauts : rug (prob. p_rug / jour, chute de 70-95 % instantanée), pompe (prob. p_pump / jour, +30-100 %).
Retourne la trajectoire des prix relatifs à l'entrée (1.0 au départ)."""
import math, random

PAS_PAR_JOUR = 2880          # 30 s

def trajectoire(r: random.Random, sigma_h: float, edge_jour: float = 0.0, p_rug: float = 0.03, p_pump: float = 0.10):
    sig = sigma_h / math.sqrt(120)                      # 120 pas de 30 s par heure
    # compensation : les sauts ont une espérance non nulle ; on la retire de la partie continue pour que le marché
    # soit une martingale (aucun avantage) quand edge_jour = 0. (Rug : facteur moyen 0,175 ; pompe : 1,65.)
    esp_saut = (1 + p_rug * (0.175 - 1)) * (1 + p_pump * (1.65 - 1))
    drift = (edge_jour - math.log(esp_saut)) / PAS_PAR_JOUR
    saut_rug = r.randrange(PAS_PAR_JOUR) if r.random() < p_rug else -1
    saut_pump = r.randrange(PAS_PAR_JOUR) if r.random() < p_pump else -1
    p, out = 1.0, []
    for t in range(PAS_PAR_JOUR):
        p *= math.exp(r.gauss(-sig * sig / 2 + drift, sig))
        if t == saut_rug: p *= 1 - r.uniform(.70, .95)
        if t == saut_pump: p *= 1 + r.uniform(.30, 1.0)
        out.append(p)
    return out

def jeton(r: random.Random):
    return math.exp(r.gauss(math.log(0.12), 0.35))      # sigma horaire propre au jeton
