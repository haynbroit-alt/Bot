# Critères de réussite et de rejet — à REMPLIR ET DATER AVANT de regarder le moindre résultat

Date et heure de gel : ____________   (après cette date, ce fichier ne change plus ; toute modification = nouvelle version datée)

1. Mesure : espérance nette par trade, en unités de mise, frais compris (`python -m temoin paires.csv`).
2. Le score est DÉMONTRÉ si : verdict du Témoin = DÉMONTRÉ **et** borne basse de l'IC95 de l'espérance du robot > 0.
3. Le score est RÉFUTÉ si : verdict du Témoin = RÉFUTÉ, ou espérance < 0 avec IC95 entièrement < 0 à 160 paires.
4. Sinon : NON DÉMONTRÉ — ça ne veut pas dire « nul ». On continue ou on arrête, décision humaine.
5. Nombre de variantes du score essayées avant gel : ____ (à noter, pour ne pas tricher sans le vouloir).
6. Plafond de pertes accepté pour toute la phase réelle : ____ $ (jamais relevé en cours de route).
