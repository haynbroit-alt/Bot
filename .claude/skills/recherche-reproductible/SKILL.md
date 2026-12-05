---
name: recherche-reproductible
description: Protocole de recherche pour trouver ce qui est vrai (trading, Solana, maths, science) : hypothèses fixées avant lecture, reproduction, attaque de ses propres résultats, étiquettes PROUVÉ/HYPOTHÈSE. À utiliser dès qu'on cherche un avantage, une découverte ou qu'on confronte une idée à des données.
---
# Protocole (priorité : vrai > confirmé)
1. **Chercher d'abord ce qui existe** (articles, brevets, méthodes) ; noter ce qu'on n'a lu qu'en résumé.
2. **Écrire l'hypothèse et le critère de rejet AVANT de regarder** (docstring du script ou `criteres.md`). Compter les tests : corriger (Bonferroni). Si on change de source ou de réglage après avoir vu un résultat, le DIRE.
3. **Données réelles d'abord**, simulation seulement pour calibrer ; une simulation ne prouve pas la réalité. Toujours un test « sans avantage » : le résultat doit sortir ≈ frais ou ≈ 0 (sinon bug, cf. pompes non compensées).
4. **Attaquer son résultat** : deux moitiés de période, retrait du pire événement, coûts ×10, autres actifs, biais de survie nommé.
5. **Étiqueter** PROUVÉ (exécuté, reproductible) / HYPOTHÈSE / INCONNU ; finir par « Mon erreur la plus probable ».
6. Tout script : lecture seule, aucun ordre, aucune clé, aucun envoi de données personnelles. Données committées avec leur date pour pouvoir refaire le calcul.
Outils du dépôt : `lab/marche.py` (soufflerie), `lab/reel/` (vrais prix), `lab/solana/` (rendements, TSMOM), `temoin/` (juge exact, e-processus, espérance nette).
