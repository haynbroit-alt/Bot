# Audit indépendant de stratégie de trading — « Est-ce que ça résiste, ou est-ce du hasard ? »

**Pour qui :** vendeurs de bots / signaux / formations, traders qui ont un backtest, créateurs de stratégies qui veulent une preuve crédible à montrer. 
**Ce que vous obtenez :** un rapport clair en français disant ce qui tient, ce qui est fragile et pourquoi — sans flatterie.

## Ce que je teste (réellement, avec code exécuté)
1. **Hasard :** votre résultat dépasse-t-il ce que donnerait le hasard, *compte tenu du nombre de variantes essayées* (Sharpe déflaté) ?
2. **Intervalle de confiance** par blocs (les rendements consécutifs ne sont pas indépendants).
3. **Dépendance aux meilleurs jours :** le gain disparaît-il sans les 5 meilleurs ?
4. **Stabilité dans le temps :** chaque tiers de la période est-il positif ?
5. **Coûts :** frais, glissement, liquidité — recalculés avec vos hypothèses et avec des hypothèses pessimistes.
6. **Biais classiques :** survivants, regard vers l'avenir, doublons, jetons impossibles à revendre (sur Solana : devis de revente réels).
7. **Hors-échantillon :** période jamais vue, règle gelée par empreinte avant lecture.

## Livrables
| Formule | Contenu | Prix indicatif* | Délai |
|---|---|---|---|
| **Flash** | Rapport sur une série de rendements (CSV), verdict + 5 points d'échec/réussite | 49 € | 48 h |
| **Complet** | Flash + recalcul des coûts réels + test hors-échantillon + 1 relecture contradictoire | 149 € | 5 jours |
| **Preuve publique** | Complet + rapport certifié par empreinte, utilisable comme page de preuve | 299 € | 7 jours |

*Prix de lancement à valider par les premiers clients (HYPOTHÈSE : 50–300 € est acceptable pour qui vend un bot ; à tester sur 10 contacts).

## Ce que je ne fais pas
- Je ne promets aucun gain futur et je ne gère pas d'argent.
- Un verdict « RÉSISTE » n'est pas une preuve de rentabilité : seule une validation en avant sur de vraies données le devient.
- Je ne maquille pas un résultat : un verdict « FRAGILE » est livré tel quel, même si vous payez.

## Preuve de sérieux
Le même protocole a déjà éliminé **12 de mes propres idées** (régimes, flux d'ordres, propagation, effet loterie, noms de jetons…), avec les résultats publiés dans le dépôt. Un auditeur qui sait dire « non » à ses propres découvertes est celui qu'on peut croire.
Exemples : `offre/exemples/` (3 stratégies publiques auditées). Outil : `offre/audit_strategie.py` (auto-test : 0/10 faux positifs sur du bruit, 10/10 détection d'un signal fort, signal faible non détecté — limite documentée).
