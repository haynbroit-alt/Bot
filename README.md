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
