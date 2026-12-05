# Registre global du laboratoire (état au 2026-12-05) — une seule source de vérité

Règle : un résultat n'est « découverte » que s'il passe (1) hors-échantillon, (2) l'attaque, (3) le seuil corrigé du NOMBRE TOTAL d'essais, (4) un test en avant, (5) les coûts réels. À ce jour : **aucune découverte**.

## Compteur global d'essais (pour la correction de Bonferroni globale)
- Avant cette série (labo, tournoi, universalité, jetons) : >= 183 (journal des jetons) ; autres labos non recomptés ici -> on retient 183 comme plancher.
- Régimes : 1 + 12 variantes ; croisement des sciences : 17 ; mécanismes : 4 + 1 ; graphiques : 3 + 2 attaques ; MAX : 2.
- Comportement (gelés, non lus) : HB 5 + M 5 + K 5 = 15 ; noms de jetons : 30.
- **Plancher cumulé ≈ 183 + 13 + 17 + 5 + 5 + 2 + 15 + 30 = 270 essais** -> seuil global 0,05/270 ≈ **0,00019**.
- Conséquence : l'ancrage au plus haut 365 j (p = 0,0030 hors-échantillon) ne passe PAS ce seuil global. Il reste une PISTE, décidée uniquement par le test en avant (règle gelée, hash 05f9c319ddb8c8aa, 26 semaines).

## Statuts
| Famille | Résultat | Statut |
|---|---|---|
| Tournoi 14 stratégies + attaque des coûts | la tendance réduit la chute, pas de gain net démontré | ÉCARTÉE (gain) / retenue (risque) |
| Labo autonome (signaux journaliers) | rien de tradable ; `min30` non réfutée | PISTE (test en avant, 26 sem.) |
| Universalité des schémas | effets dilués par la dérive des actifs | ÉCARTÉE |
| Attention Wikipédia | nul | ÉCARTÉE |
| Rendements stablecoins | 5-12 %/an persistants, risque de contrepartie non mesuré | HYPOTHÈSE (hors trading) |
| Langage (HN) et noms de jetons | HN nul ; noms : n trop petit | ÉCARTÉE / INCONNU |
| Jetons neufs : achat aveugle | panier témoin 0 gagnant sur 20, perte moyenne −19 % | PROUVÉ (référence) |
| Jetons neufs : revente | 68 % revendables (25/37), échecs = vrais NO_ROUTES_FOUND | PROUVÉ (IC large) |
| Régimes (méta-bot) | +62 % en un découpage, 0/12 variantes significatives en avant-glissant | ÉCARTÉE |
| Croisement des sciences (S1-S5) | 0/15 | ÉCARTÉE |
| Contagion des chutes (S6) | = regroupement de volatilité, pas de sens prédit | RISQUE seulement |
| Effet loterie MAX (S7) | résidu positif après volatilité, non tradable | ÉCARTÉE |
| Flux de stablecoins -> prix | le prix précède le flux | ÉCARTÉE |
| Flux d'ordres | nul, rotation mange tout | ÉCARTÉE |
| Propagation BTC/ETH -> alts (1 h) | +0,20 % brut, −0,30 % net | ÉCARTÉE aux frais actuels |
| Nombres ronds (support/résistance) | signe inversé entre périodes | ÉCARTÉE |
| Ancrage plus haut 365 j | résiste au momentum/volatilité, pas au seuil global | PISTE (test en avant) |
| Comportement des portefeuilles (HB, M, K) | gelés, en collecte | INCONNU |
| Offre d'audit | outil et page prêts ; l'utilisateur ne veut pas vendre pour le moment | EN PAUSE |

## Biais connus transversaux
Survivants (univers crypto actuel), un seul cycle de marché, puissance statistique faible, coûts modélisés et non exécutés, relecteur = IA (pas un humain extérieur).

## Pistes vivantes et échéances
1. `min30` et ancrage : évaluation après 26 semaines (règles gelées).
2. Jetons neufs : 20 000 pools -> règle gelée -> vérificateur indépendant.
3. Comportement HB/M/K : premier test à 100 pools avec résultats à 60 min, seuil global.
4. Nettoyer le biais des survivants (archives de paires retirées) : à vérifier.
