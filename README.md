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
