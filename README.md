# Bot — le Témoin et la revue du robot Solana

Ce dépôt ne contient **pas** le robot de trading. Il contient l'outil qui dit **honnêtement s'il gagne**, plus la revue complète du robot.

## Le problème en une phrase
Le robot juge sur le « taux de x2 », mais un jeton très agité touche x2 souvent **sans aucun avantage réel** (voir `RAPPORT-REVUE-ROBOT.md`, B1). Il faut donc comparer le robot à un tirage au sort.

## Ce qui est dedans
| Fichier | À quoi ça sert |
|---|---|
| `RAPPORT-REVUE-ROBOT.md` | La revue : 6 points bloquants, 15 importants, 16 mineurs |
| `temoin/core.py` | Le Témoin : tirage reproductible + juge (test exact, faux verdicts mesurés ≤ 5,5 %) |
| `temoin/expectancy.py` | Espérance nette par trade avec intervalle de confiance |
| `criteres.md` | À remplir et dater AVANT de regarder les résultats |
| `outils/hasard_b1.py` | Reproduit la preuve de B1 (prix sans avantage, 24 h, stop à x0,6) |
| `outils/verifier.sh` | Les vérifications « à vérifier » du rapport, en lecture seule |
| `tests/` | 4 tests (`python3 -m unittest discover -s tests -t .`) |

## Utilisation
```
python3 -m temoin paires.csv      # colonnes : jour,resultat_robot,resultat_temoin
python3 outils/hasard_b1.py       # le hasard seul donne ~13 % de x2 à 12 %/h d'agitation
sh outils/verifier.sh /chemin/du/robot   # par qui a le code ; ne touche à rien
```

## Ce qui est prouvé, ce qui ne l'est pas
- **Prouvé (exécuté le 05/12/2026)** : tests verts ; la simulation redonne 13,0 % de x2 et 42,5 % de stops à 12 %/h, gain moyen ≈ 0.
- **Non prouvé** : que le score du robot vaille quelque chose ; que le code du robot ait les défauts listés (le code n'a pas été vu, seulement des extraits).
- **Limite du Témoin** : à 160 paires il ne voit pas un petit avantage (23,5 % de détection pour 13,1 % contre 6,4 %). « NON DÉMONTRÉ » ≠ « nul ».
- Ce n'est pas un conseil financier. Aucune clé, aucun ordre, aucun réseau dans ce dépôt.

## Piste testée : test séquentiel « à tout moment valide » (`temoin/sequentiel.py`)
Mesuré (400 mondes, 160 paires, `outils/compare_sequentiel.py`) : faux verdicts 1,0 %, détection 84 % (13,1 % vs 1,8 %) contre 86 % pour le juge actuel. **Pas meilleur**, mais permet de regarder après chaque paire. Il ignore les chocs communs d'une même journée : le juge par jour reste la référence. Utilisable comme alarme précoce seulement.

## La soufflerie (`lab/`) — faux marché où la vérité est connue
Modèle (hypothèses, PAS la réalité) : prix martingale à agitation 12 %/h, rugs 3 %/jour, pompes 10 %/jour, frais 3 %. Le test `tests/test_lab.py` vérifie que le marché sans avantage a bien un prix final moyen de 1.

Résultats mesurés (05/12/2026) :
1. **Sans avantage, tout bot perd les frais** : espérance −2,7 % à −3,1 % par trade, IC95 qui exclut 0 (`python3 lab/exp_sentinelle.py`).
2. **La sentinelle B2 (30 s au lieu de 15 min) n'améliore rien dans ce modèle** : écart −0,3 % à +0,2 %, dans le bruit. Le rapport disait que le gain était « dans les chutes brutales » : un rug instantané ne s'évite pas à 30 s. La sentinelle ne vaudrait que si les effondrements réels sont *graduels* (à mesurer sur le journal du vrai robot). Elle reste utile pour réessayer une vente ratée, ce qui n'est pas modélisé ici.
3. **Le Témoin est lent à voir un avantage** (`python3 lab/exp_temoin.py`, 40 mondes, 160 paires) : avantage 0 → DÉMONTRÉ 0 %, RÉFUTÉ 5 % (faux verdict, conforme au risque visé) ; +5 %/jour → 7,5 % ; +10 %/jour → 10 % ; +20 %/jour → 37,5 %. **Conséquence : valider un avantage réaliste demande bien plus de 160 paires (probablement des centaines de jours de papier).** « NON DÉMONTRÉ » sera le verdict normal pendant longtemps.

Une erreur de ma part, corrigée avant publication : mes pompes non compensées plantaient un avantage de +6 %/jour sans que je le veuille (espérance +2,7 % au lieu de −3 %). C'est pour cela que le test de martingale existe.

## Premier test sur de VRAIS prix (`lab/reel/`, 05/12/2026)
Données publiques GeckoTerminal : 50 pools Solana (tendance + nouveaux), bougies 1 min, ~16 h chacune. Entrées simulées toutes les 30 min **sans aucun signal**, règles du rapport (stop x0,6 ; 50 % à x2 ; sortie à 8 h ; frais 3 %). Sortie complète : `lab/reel/resultat_2026-12-05.txt` ; refaire : `python3 lab/reel/analyse.py lab/reel/donnees_2026-12-05.json 480`.

| Mesure (1 637 entrées, IC95 par pool) | Résultat |
|---|---|
| x2 atteint en 8 h | 5,1 % |
| Stop touché | 5,6 % |
| Sortie moyenne quand le stop est touché | **x0,377**, pas x0,6 (contrôle 1 min) ; x0,353 à 15 min |
| Stops précédés d'une chute x0,8 → x0,6 en moins de 15 min | 55 % |
| Espérance nette, contrôle 1 min | −1,1 % [−8,4 % ; +7,0 %] |
| Gain de surveiller à 1 min plutôt que 15 min | −0,6 % [−1,5 % ; +0,0 %] |

Lecture (PROUVÉ sur cet échantillon, pas plus) :
- **Le stop à x0,6 ne protège pas** : quand il se déclenche, on sort en moyenne à x0,38 (gaps). La perte réelle d'un stop est d'environ −62 %, pas −40 %.
- **La sentinelle B2 ne montre aucun gain** (estimation légèrement négative, borne haute ≈ 0), comme dans la soufflerie : plus de la moitié des chutes sont trop rapides pour être évitées à 15 min comme à 1 min.
- L'espérance sans signal est indistinguable de zéro avec 50 pools (IC ±8 %). Ce n'est **pas** la preuve qu'il n'y a pas de frais : mes prix sont des clôtures sans impact de marché, donc optimiste.

Limites : 50 pools choisis après coup (biais de survie), une seule journée, clôtures 1 min (minutes sans échange remplies par le dernier prix), pas de glissement ni d'impact de prix sur les sorties, entrées chevauchantes (IC corrigé par pool).

## Au-delà des mèmecoins : Solana entière (05/12/2026)
**1. Coût réel d'un aller-retour, mesuré par devis Jupiter** (36 jetons, `lab/reel/cout_aller_retour.py`, données `lab/reel/cout_2026-12-05.json`; devis indicatifs, rien d'exécuté, hors frais réseau fixes) :

| Liquidité du pool | n | Coût aller-retour médian (15 $) |
|---|---|---|
| < 25 k$ | 3 | 4,4 % |
| 25–100 k$ | 9 | 2,1 % |
| 100–500 k$ | 10 | 0,8 % |
| > 500 k$ | 14 | 0,2 % |

Le « 3 % de frais » du dossier n'est vrai que pour les pools minces. Un filtre de liquidité est un levier de coût mesuré (HYPOTHÈSE à confirmer en exécutant de vrais petits échanges : décision humaine, dépense).

**2. Rendement sans trader** (`lab/solana/rendements.py`, DefiLlama) : staking SOL ≈ 4,9 %/an (JitoSOL, 554 M$ de TVL) ; prêt de stablecoins 4,4 % (Jupiter Lend USDC) à 7,6 % (Kamino PYUSD). Référence à battre. Rendement annoncé ≠ garanti (risque de contrat, de dépeg).

**3. Momentum de séries temporelles** (`lab/solana/tsmom_sol.py`, `tsmom_robustesse.py`, prix journaliers Binance publics ; hypothèse H4 fixée avant lecture : « long si les 30 derniers jours > 0, sinon cash, bat garder ») :
- SOL, 2 308 jours : Sharpe **+1,13** contre +0,40 ; différence +0,73, IC95 par blocs [+0,15 ; +1,30]. BTC : +0,48 [−0,08 ; +0,95] ; ETH : +0,53 [+0,03 ; +1,00].
- Attaques : tient dans les deux moitiés (1,38 / 0,82 contre 0,47 / 0,33) ; fenêtres 10 à 90 j toutes meilleures que garder ; coût 1 % par échange → Sharpe 0,83 (25 échanges/an) ; baisse maximale −0,88 contre −3,29 (log) : le gain vient surtout d'éviter les krachs.
- **Réserves** : (a) SOL est un survivant choisi après coup : le rendement absolu est gonflé, seule la comparaison relative est crédible ; (b) j'ai d'abord testé sur 183 jours (GeckoTerminal) → non concluant, puis changé de source pour Binance : changement après résultat, signalé ; (c) un seul régime de marché ; (d) le passé ne garantit rien. Statut : **HYPOTHÈSE soutenue, pas prouvée**. Prochain test : hors échantillon, en papier, sur le Témoin.

## Tournoi de 14 méthodes (`lab/tournoi.py`, résultats datés `lab/resultat_tournoi_2026-12-05.txt`)

Pour sortir de « toujours la même expérience » : 14 manières différentes de gagner, mêmes prix réels (Binance public, 17 actifs dont SOL, JUP, JTO, PYTH, RAY et mèmecoins survivants), même coût (0,20 % par rotation), mêmes règles écrites avant lecture, test contre le hasard (décalage circulaire, 2 000 tirages), seuil Bonferroni 0,05/14 = 0,0036.

| Famille | Résultat (univers « tous », Sharpe) |
|---|---|
| Suivre la tendance (cassure 20 j, tendance 30 j, croisement MM) | **+1,70 / +1,41 / +1,39**, p = 0,0005 ; garder = +0,92 |
| Suivre une pompe +15 % (3 j) | +1,04, p = 0,001 (mais deuxième moitié ≈ 0,08) |
| Acheter les creux (−10 %, −2σ, RSI2, flop-3) | 0,69 / 0,07 / −0,29 / 0,17 : rien de robuste |
| Top-3 momentum 14 j, 3 moins volatils, compression→cassure | 0,89 / 0,64 / 0,86 : non significatifs après correction |
| Week-end seulement | 0,31, p = 0,48 : rien |
| **Contrôle** : entrées au hasard | 0,34, p = 0,29 : non significatif (le test se comporte comme prévu) |

Attaques (`lab/tournoi_attaque.py`) : la cassure 20 j garde Sharpe 1,44 à coût ×5 et 1,11 à ×10, avec une baisse maximale 2 à 3 fois plus faible que garder ; la tendance 30 j (18 échanges/an) s'effondre à 0,51 à coût ×10. Sur les mèmecoins survivants seuls : cassure +0,98 (p = 0,019, non significatif après correction) ; sur l'écosystème Solana : +0,89 (p = 0,051).

**Lecture honnête** : les règles de tendance ne créent pas plus de rendement total que garder (log total ≈ 6,7–6,9 contre 7,2) ; elles **réduisent les chutes** (−0,49 contre −1,52) donc améliorent le rapport rendement/risque. Seconde moitié de période nettement plus faible pour toutes. **Réserves** : actifs survivants (garder est gonflé), un seul grand cycle, coût fixe supposé, pas d'exécution réelle. Statut : **HYPOTHÈSE soutenue** (tendance = gestion du risque), pas une preuve de gain.

**Test horaire sur mèmecoins** (46 pools, 1 476 points) : le momentum de rang est **négatif** (IC −0,068 ; p≈0,005) : les gagnants des heures précédentes ont tendance à redescendre à 24 h ; rebond après +50 % : non significatif (28 événements) ; volume : non significatif. Faible puissance, pools survivants : **HYPOTHÈSE**.

## Laboratoire financier autonome (`lab/labo/`, résultats datés 2026-12-05)

Spot, long seulement, **aucun levier, aucun emprunt, aucun argent réel**. 142 paires Binance (≥ 120 j d'historique, ≥ 1 M$/jour), 3 398 jours, empreinte des données `bfeec5e423c4c850`. 33 signaux (élan, retournement, volatilité, asymétrie, effet loterie MAX, volume, **flux acheteur/vendeur « taker »**, taille moyenne des ordres, illiquidité, bêta, risque propre, autocorrélation, position dans la bougie, divergence prix/volume + produits de rangs) × 3 horizons + 84 combinaisons par paires = **183 essais comptés**. Découverte sur 60 % des jours, **holdout 40 % non lu avant gel** de la liste de candidats ; correction Benjamini-Hochberg 10 % puis Bonferroni sur les candidats ; entrée à l'ouverture suivante ; coût 0,25 % par unité échangée (×4 en stress).

**Témoins du laboratoire (il se juge lui-même d'abord)** :
- *Bruit* (mêmes signaux affectés à d'autres actifs, 20 répétitions) : 0,85 candidat en découverte et **0,1 confirmé** au holdout en moyenne → le pipeline ne fabrique pas de découvertes.
- *Signal planté* (IC 0,04) : détecté (p ≈ 0 en découverte, 0,000–0,044 au holdout) ; à IC 0,02 la puissance est marginale → un effet plus faible que ça est invisible ici.

**Contamination trouvée en cherchant à détruire le résultat** : l'univers contenait 20 actions/ETF tokenisés (SPYB, QQQB, GOOGLB…, listés en 2026) et 1 jeton arrimé (UUSDT), tous à faible volatilité et présents seulement dans le holdout. Règle d'exclusion objective ajoutée, tout relancé : résultats quasi inchangés (v1 conservée dans `resultat_v1_contamine_2026-12-05.json`).

**Ce qui est réel (PROUVÉ sur ces données, confirmé hors échantillon)** : 102 des 148 candidats sont confirmés, mais ce sont surtout des variantes de deux régularités : (1) **faible volatilité / faible amplitude / faible « MAX » → meilleur rang de rendement futur** (IC −0,06 à −0,10, stable en découverte et holdout) ; (2) **retournement à court terme** (IC −0,03 à −0,04).
**Ce qui n'est pas exploitable** : ces effets portent sur le *rang* (la médiane), pas sur la moyenne. En long seulement, le tiers « faible volatilité » ne fait pas mieux que le panier (excès brut ≈ 0 à +9 %/an, net ≈ −5 à +4 %/an, IC95 contient 0). Le retournement est mangé par les coûts (rotation quotidienne : −50 à −120 %/an net). **Aucun des 102 n'a un IC95 d'excès net strictement > 0.**

**Piste la plus forte (HYPOTHÈSE, non prouvée)** : `min30` (pire jour sur 30 j le moins mauvais), h = 7 j : excès net **+21 %/an** [−7 % ; +47 %], coût ×4 : +8 % ; univers ≥ 10 M$/jour : +29 % [+1 % ; +56 %] (mais 3 variantes regardées, donc non significatif après correction) ; entrée décalée d'un jour : +23 %. Par année (information) : +113 % (2020), +18, −9, −12, +17, +23, +14 % : **négatif en 2022 et 2023**. Un seul grand cycle, un seul holdout.

**Test en avant, gelé** : `lab/labo/papier.py` pré-enregistre la règle H6 (aucun argent) dans `registre_papier.jsonl` ; verdict seulement sur des jours *postérieurs* au 2026-12-05 : H6 confirmée si l'excès net cumulé sur ≥ 26 périodes de 7 jours a un IC95 > 0, sinon réfutée.

Limites : paires survivantes (cotées aujourd'hui), un seul grand cycle, pas de vraie exécution, données journalières seulement. Cimetière : faible volatilité long seul (excès ≈ 0), retournement quotidien (coûts), taille d'ordre/illiquidité (≈ 0).

## Universalité des schémas (`lab/labo/universalite.py`, résultat daté 2026-12-05)

Idée testée : « la plupart des actifs reproduisent les mêmes schémas ». 10 schémas d'événements (chute −10/−20 %, pompe +15 %, pic de volume ×3, cassure 20 j, 3 baisses, 5 baisses sur 7, proche du plus bas 90 j, compression de volatilité, grande amplitude) × 3 horizons ; excès sur le panier du jour ET sur la dérive propre de chaque actif ; unité indépendante = l'actif (121 cryptos ; 20 actions/ETF tokenisés, ~6 mois) ; découverte 60 % puis holdout, Bonferroni sur 30 essais.
Résultat : **les schémas positifs de la découverte ne se répliquent pas** (pompe +1,9 % → −2,0 %, chute −20 % +1,0 % → −5,0 %, cassure +0,5 % → −0,4 %). Seuls 6 schémas « répliqués » existent, **tous négatifs** (compression, proche du plus bas, 5 baisses, pic de volume : l'actif fait moins bien que le marché de 0,4 à 0,9 % par événement) : utiles comme **filtre d'évitement**, pas exploitables en long seulement (vendre à découvert = emprunt, interdit). Actions tokenisées : trop peu d'événements pour conclure (INCONNU). Source d'actions classiques (stooq) protégée par une vérification anti-robot : non contournée.

## Agent des nouveaux tokens Solana (`agent_tokens/`) — état et contre-expertise

Collecteur continu (tous les pools GeckoTerminal, 14 instantanés de 5 min à 24 h, audit Jupiter), `etude.py` (coûts complets : frais 1 %/côté + impact + 0,15 $ fixe, négociable si liquidité ≥ 1 000 $, stop subi aux instantanés), `scientifique.py` (vérificateur indépendant), `papier_live.py` (achats/reventes simulés avec de vrais devis Jupiter), `executeur.py` (aucun code de transaction réelle ; portes : verdict PASS lié par hash + autorisation humaine écrite, expirant à 7 jours, bornes dures 100 $ / 20 $ par jour).
**Un réviseur indépendant a trouvé 3 défauts critiques, tous corrigés avant toute conclusion** : (C1) les pools trop jeunes ou aux instantanés ratés étaient comptés en perte totale → créneau absent = non observé (exclu, jamais une perte), seuls les pools aux créneaux échus comptent ; (C2) le vérificateur ne pouvait jamais rendre PASS (placebo à 300 tirages contre un seuil de 3e-4) → tirages ≥ 20/seuil, placebo stratifié sur la liquidité, bootstrap par blocs horaires, journal d'essais append-only, règle gelée par hash et pools postérieurs au gel seulement ; (C3) l'audit Jupiter (pris à 8-20 min) servait à des décisions à 5-10 min → utilisé seulement s'il précède l'instantané. Plus : doublons de token, panne réseau confondue avec « inconnu », erreurs transitoires confondues avec « pas de route », fuseau horaire, 10 tests verts dont un test d'accord etude/scientifique sur 600 chemins aléatoires.
**Puissance du vérificateur (auto-test, données synthétiques à queues lourdes)** : bruit pur → 0 PASS ; avantage net planté de +15 % par transaction avec 300 transactions → PASS 6 fois sur 8 ; +8 % → non détecté. Il ne voit donc que de GROS avantages ; en dessous, le verdict sera INCONNU ou FAIL, jamais un PASS complaisant.
**Statut : collecte en cours (~20 pools/min ; 20 000 pools ≈ 16 h). Aucun résultat de stratégie n'existe encore. Verdict actuel : INCONNU.**

## Balayage d'opportunités hors trading (`lab/opportunites/`, 2026-12-05)

- **Attention du public (pages vues Wikipédia, 16 cryptos, H8)** : aucune relation avec les rendements futurs (IC −0,003 à +0,044, p ≥ 0,24). Faible puissance (16 actifs) : **INCONNU/nul**, pas une preuve d'absence.
- **Persistance des rendements stablecoin DeFi (219 pools ≥ 5 M$, ≥ 70 j d'historique, H7)** : les rendements **persistent** : APY médian 6,3 % → 6,9 % à 60 jours dans la tranche 5-10 % (seuls 5 % ont perdu plus de la moitié) ; tranche 10-15 % : 12,1 → 12,7 %. H7 (« les hauts rendements s'effondrent ») est **réfutée sur cette période**. Réserves : pools survivants, risque de contrat et de dépeg non mesuré (le TVL a chuté de >50 % dans 9 à 20 % des pools : sortie massive possible), un seul régime. Rendement réalisé typique ≈ 1,2 % par 60 jours (≈ 7 %/an) avant risque.

## Le langage humain comme donnée (`lab/langage/`, résultat daté 2026-12-05)

46 550 titres Hacker News (2017-2026) sur bitcoin/crypto/ethereum/blockchain/solana/defi → 10 variables mathématiques quotidiennes (attention, engagement, peur, avidité, incertitude, répétition, nouveauté, silence, indice Peur/Avidité, + 3 produits), écarts normalisés par le passé (aucun regard dans le futur). 39 tests (13 variables × 3 cibles : rendement 1 j, 3 j, amplitude du lendemain), découverte 60 % / holdout 40 % sur BTC, réplication ETH, Bonferroni, témoin par décalage circulaire.
- **En apparence trois relations répliquées (BTC + ETH, hors échantillon)** : attention (+0,10), engagement (+0,08) et indice Peur/Avidité (−0,11 : plus de peur → plus d'amplitude) prédisent l'**amplitude** du lendemain, pas le sens.
- **Elles tombent sous les attaques** : (1) témoin par décalage circulaire : un |t| maximal aussi grand (4,08) arrive par hasard dans **53 %** des décalages (p familial = 0,53) : la volatilité est très persistante et les variables sont lentes, le test classique est trop optimiste ; (2) ajoutées à un modèle de volatilité HAR (hors échantillon), elles n'apportent **aucun gain** (BTC −0,13 %, ETH −0,62 % ; IC95 contient 0) : elles ne disent rien que la volatilité passée ne dise déjà ; (3) aucune relation avec le **sens** des rendements (peur, avidité, incertitude, répétition, nouveauté, silence : p ≥ 0,13 au holdout).
- **Statut** : **aucune relation prédictive prouvée** ; le langage de ce forum de développeurs reflète les mouvements de marché plus qu'il ne les précède. Limites : Hacker News n'est pas la foule des spéculateurs ; lexique simple (pas de modèle de langage) ; Reddit bloqué (403, non contourné) ; GDELT (presse mondiale) limité en débit : à tenter avec pauses.
