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

## Mise à jour 2026-12-05 soir — SANS biais des survivants (336 actifs, empreinte 786ee3334773cb92, 194 paires délistées ajoutées)
- Hors-échantillon : indice −19,4 %/an (avant +2,9), momentum −38,5 % (avant +18,3), tendance −3,8 % (avant +16,1), méta-régimes +11,5 % (avant +61,6) : le biais des survivants gonflait massivement les gains.
- Ancrage plus haut 365 j : IC brut hors-éch. +0,065 (t 3,26) mais IC découverte seulement +0,007 ; résiduel (sans momentum ni volatilité) découverte +0,015 / hors-éch. +0,036 (t 2,74) ; achat net des 20 % plus proches : +0,41 %/sem hors-éch. (t 1,38, p 0,083) mais −0,17 %/sem en découverte -> INSTABLE : PISTE FRAGILISÉE.
- Nombres ronds : toujours nuls (p 0,70 et 0,56).
- Comportement HB/M/K : 84 pools avec transactions (cible 100 avec résultats à 60 min) : tout INCONNU.

### Retests complémentaires sans survivants (même soir)
- Croisement des sciences S1-S5 : toujours 0/15. S6 (contagion) reste du regroupement de volatilité. S7 (MAX) : IC brut −0,086 (t −7,35) mais résiduel après volatilité +0,027 et achat net du panier « petit MAX » = +0,10 %/sem (t 0,42), −0,28 %/sem en découverte -> ÉCARTÉE, confirmé.
- Régimes (avant-glissant, 12 variantes) : méta bat la meilleure unique 65 % des années, 0/12 significatives ; la règle simple « momentum si tendance haussière » (+48 %/an) fait mieux que le méta (+44 %) -> ÉCARTÉE, confirmé. (Rendements annualisés arithmétiques : gonflés par la volatilité, à ne pas lire comme gain réel.)
- `min30` : hold-out 10 M$/jour : excès net +32 %/an, IC95 [+2,9 % ; +62,0 %], coût x4 : +21,7 % ; univers 1 M$ : +19,6 % [+0,9 % ; +38,7 %] ; avec entrée décalée d'un jour : +16,4 % [-4,9 % ; +37,5 %] (non significatif). Années négatives : 2020 (−91 %) et 2022 (−29 %). Piste RENFORCÉE légèrement (survit aux délistés) mais encore non significative au seuil global (270 essais) : décidée par le test en avant (26 semaines).

## Registre chaîné (2026-12-06)
`lab/registre/registre.py` : registre append-only chaîné SHA-256. Corrigé par rapport au prototype ANT reçu : (1) PROUVÉ exige des vérifications rejouées à l'écriture (plus de booléen contournable) ; (2) CONFLIT exige un test binomial ET un contrôle propre, sinon INSTRUMENT_SUSPECT. Tests : `tests_registre.py` (8 passés). Contenu : `lab/registre/registre.jsonl` (6 résultats existants). Limite : réécriture complète de la chaîne possible, d'où ancrage de la tête dans git.
