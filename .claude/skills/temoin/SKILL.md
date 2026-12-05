---
name: temoin
description: Valider honnêtement si le score du robot de trading Solana bat le hasard (Témoin, espérance nette, critères datés). À utiliser quand l'utilisateur parle du robot, de backtest, de x2, de rentabilité ou de validation du score.
---
# Le Témoin — mode d'emploi
Règles : lecture seule sur le robot ; jamais de clé, d'ordre ni de réseau depuis ce dépôt ; toute dépense = demander d'abord. Répondre en français, conclusion d'abord, étiqueter PROUVÉ / HYPOTHÈSE / INCONNU.
1. `criteres.md` doit être rempli et daté AVANT de lire un résultat. Sinon, le faire remplir en premier.
2. Données : CSV `jour,resultat_robot,resultat_temoin` (unités de mise, frais compris).
3. Lancer `python3 -m temoin paires.csv`. Verdicts : DÉMONTRÉ / NON DÉMONTRÉ / RÉFUTÉ. « Non démontré » ne veut pas dire « nul » (puissance faible à 160 paires pour un petit écart).
4. Avant de conclure, citer l'espérance nette et son IC95 : si la borne basse n'est pas > 0, ne pas dire que le robot gagne.
5. Tests : `python3 -m unittest discover -s tests -t .` ; vérifications du code du robot : `sh outils/verifier.sh <dossier>`.
6. Détails et points à corriger : `RAPPORT-REVUE-ROBOT.md` (B1 à B6 d'abord).
