# Revue indépendante du robot de trading Solana

Mission 8. Version 2, corrigée après une relecture indépendante. Samedi 5 décembre 2026, 05:50 (Europe/Paris). Relecteur : Claude, modèle Fable 5.2. Travail en lecture seule. Ce n'est pas un conseil financier.

## L'essentiel en une page

**Le robot est bien protégé contre l'accident. Il n'est pas encore armé pour gagner, et il ne peut pas dire lui-même s'il gagne.**

1. **Les garde-fous sont sérieux.** Plafonds écrits dans le code, refus quand une donnée manque (avec quatre exceptions, point I8), interrupteurs d'arrêt, journal chaîné. À garder.
2. **Rien de ce qui est mesuré ne montre un avantage.** La simulation donne 1 jeton à x2 sur 10 [mesuré, dossier]. Le seuil visé était 37 % [mesuré, dossier]. Ce résultat est 6,4 fois plus probable si le vrai taux est 13,1 % (le chiffre du backtest) que s'il est 37 % [calcul].
3. **Les chiffres du backtest ressemblent à ceux du hasard.** Un prix tiré au sort, sans aucun avantage, avec une agitation de 12 % par heure, touche x2 en 24 heures dans 13,2 % des cas [calcul]. Le meilleur décile du score fait 13,1 % [mesuré, dossier]. Le score trie donc peut-être seulement les jetons agités [hypothèse — c'est ce que le Témoin mesure].
4. **Six points sont à traiter avant de faire confiance au réel.** B1 : le critère de décision. B2 : des sorties surveillées seulement toutes les 15 minutes [mesuré, dossier]. B3 : une position invendable n'est jamais comptée comme perte. B4 : une requête de vente contraire à la documentation de Jupiter. B5 : des services gratuits qui peuvent rendre le robot aveugle sans alerte. B6 : le fichier d'autorisation daté, absent des extraits.
5. **Ma fonctionnalité signature : « Le Témoin ».** À chaque jeton que le robot choisit, un jeton est tiré au sort parmi ceux qui passent les mêmes contrôles de sécurité. Les deux sont suivis sur le papier, avec les mêmes sorties et les mêmes frais. Un test exact dit si le score fait mieux que le hasard. Gratuit, reproductible, sans toucher aux plafonds ni aux veto. Le cœur est écrit et testé à part (18 contrôles sur 18).

**Ce que je conseille tout de suite (décisions humaines).**
- Vérifier B6 d'abord : une seule commande (section 8, ligne 1).
- Poser le fichier `KILL` (plus d'achats, ventes maintenues) jusqu'à la correction de B2 à B6. Cela ne coûte rien : les deux places sont déjà prises.
- `KILL` ne protège pas les deux positions ouvertes. Elles restent exposées à B2, B3 et B4. Les garder ou les vendre à la main est votre choix. Je n'ai aucune donnée pour dire lequel est le meilleur.

**Limite de cette revue.** Je n'ai pas eu le code complet, seulement le dossier de la mission (architecture, résultats, extraits de quatre fichiers). Ce que je n'ai pas pu confirmer est marqué « à vérifier ».

### Petit lexique

- **x2** : le prix a doublé depuis l'achat. **x0,6** : il a perdu 40 %.
- **Stop** : vente automatique quand la perte atteint un seuil. **Stop suiveur** : stop qui remonte avec le prix.
- **Backtest** : essai des règles sur des prix passés. **Papier** : achat simulé, sans argent.
- **Espérance** : gain ou perte moyen par trade, sur un grand nombre de trades.
- **Intervalle de confiance** : fourchette où se trouve très probablement la vraie valeur.
- **Glissement** : écart toléré entre le prix prévu et le prix obtenu. 100 points de base = 1 %.
- **Devis** : prix qu'un service (ici Jupiter) annonce pour un échange, avant de le faire.
- **RPC** : le serveur par lequel le robot lit et écrit sur Solana.
- **Lamport** : un milliardième de SOL.
- **Pool** : la réserve de jetons et de SOL qui permet d'acheter et de vendre.
- **Bras** : un des deux groupes que l'on compare (robot, témoin).
- **Empreinte** : code unique calculé à partir d'un texte ; il change si le texte change.

---

## 1. Portée, méthode et déclaration

**Ce que j'ai lu.** Le dossier `mission-8-revue-robot-trading.md` : l'architecture, les résultats déjà mesurés, et les extraits de `guard.py`, `veto.py`, `edge.py`, `bot.py`. Le brief de la mission 5, pour le contexte.

**Ce que je n'ai pas lu.** `analyser.py`, `preflight.sh`, `boucle_reel.sh`, `watchdog.sh`, `config.json`, les journaux, les fichiers d'état, et les fonctions non citées (`edge_gate`, `risk_level`, `committed_usd`, `reconcile_position`, `sign_and_send`, `position_value_usd`, `_load`, `_save`, `verify_audit`). Les dossiers `/workspace/memebot/` et `/workspace/solscan/` n'existent pas sur ma machine [mesuré : `ls /workspace/` renvoie « No such file or directory », 05/12/2026 vers 00:25].

**Déclaration.** Aucun fichier du robot n'a été modifié : je n'y ai pas accès. Aucun fichier de clé n'a été ouvert. Aucun ordre n'a été passé. Aucun paiement. Tous mes fichiers sont dans `/mnt/project-files/mission-8/`.

**Étiquettes.** [mesuré] = lu dans une source pendant ce travail, avec la source et l'heure. [mesuré, dossier] = chiffre de votre dossier, que je n'ai pas pu remesurer. [calcul] = dérivé, script joint. [exemple construit] = chiffres choisis pour illustrer un mécanisme, puis calculés. [hypothèse] = non prouvé, avec la façon de vérifier. « À vérifier » = dépend d'un code que je n'ai pas vu. Un nombre sans étiquette est une définition, un réglage que je propose, ou la reprise d'un chiffre déjà étiqueté dans le même point.

**Preuves jointes.** `preuves/calculs.py` et `calculs.out` (tous les [calcul]). `preuves/preuves_lecture.py` et sa sortie (reproductions P1 à P7, hors robot, avec les fonctions recopiées du dossier). `preuves/autotest.out` (tests de la fonctionnalité signature). `review/REPORT.md` (la relecture indépendante et ce que j'en ai fait).

**Une incohérence dans le dossier.** Il dit « en réel depuis le 3/12/2026 22:02 » et « CATE ouvert le 2/12 ». Le brief de la mission 5 parle d'un achat réel de CATE le 2 décembre. À clarifier : la date du 3 est sans doute celle de la nouvelle boucle.

---

## 2. Ce qui est solide et ne doit pas être dégradé

- **Bornes dures sans correction silencieuse.** `guard.py`, `validate_config` : une configuration hors bornes arrête le robot au lieu d'être « réparée ».
- **Mises et adresses figées.** `guard.py`, `clamp_stake` et `validate_config` : paliers exacts 5 / 10 / 15 $ [mesuré, dossier], adresses comparées à des constantes, préfixe interdit refusé.
- **Refus quand la source ne répond pas.** `veto.py`, `rugcheck_veto` et `coordinated_holders_veto` ; `bot.py`, `honeypot_check`. Quatre exceptions à corriger : point I8.
- **Anti double-achat.** `guard.py`, `intent_begin` / `intent_end`, et `bot.py`, `try_buy` : l'intention est écrite avant l'envoi, l'état est sauvé juste après la transaction, un résultat inconnu bloque les achats.
- **Interrupteurs et disjoncteurs.** `buys_allowed`, `record_trade`, `record_cycle`. L'interrupteur `KILL_ALL` est décrit par le dossier, je ne l'ai pas vu dans les extraits.
- **Journal d'audit chaîné par empreintes**, avec une commande de vérification (décrit par le dossier ; la fonction n'est pas dans les extraits ; voir M9).
- **Décision sans modèle de langage.** `edge.py`, `score` : régression logistique à poids fixes.
- **Mesure sur la chaîne.** `bot.py`, `do_sell` : le produit d'une vente est lu dans la transaction.
- **Contrôle Token-2022** (`honeypot_check`) et plafond de frais par rapport à la mise (`try_buy`).
- **Vente test exigée avant tout achat réel.** `buy_block_reason`, « vente test réelle non prouvée ».
- **Honnêteté des mesures.** Le dossier dit lui-même que le backtest « n'est pas une preuve de rentabilité » et liste ses biais.
- **Pas de Kelly, pas de copy-trading, pas d'API payante.** Rien à changer.

---

## 3. Points bloquants

### B1 — Le critère de décision mesure l'agitation, pas le gain

**Problème.** Le score estime la « probabilité de x2 en 24 h » (`edge.py`, `score`). Le dossier dit que seule la volatilité a aidé de façon nette. Or un jeton agité touche plus souvent x2 en 24 heures, et plus souvent son stop.

**Démonstration.** Je simule un prix tiré au sort, sans aucun avantage, avec un stop à x0,6, pendant 24 heures [hypothèse de modèle : prix sans tendance]. Agitation de 6 % par heure : x2 dans 1,0 % des cas, stop dans 8,6 %. Agitation de 12 % : x2 dans 13,2 %, stop dans 42,2 %. Agitation de 20 % : x2 dans 24,0 %, stop dans 65,1 % [calcul]. Dans les trois cas, le gain moyen avant frais reste proche de zéro (entre −1,0 % et +0,2 % de la mise) [calcul]. Le taux de x2 monte, le gain non. Le dossier donne 1,8 % de x2 en base et 13,1 % pour le meilleur décile : ce sont les ordres de grandeur d'un tirage au sort plus ou moins agité. Ce n'est pas une preuve que le score ne vaut rien. C'est la preuve que le taux de x2 ne peut pas le dire.

**Autres chiffres.** Simulation : 1 x2 sur 10 [mesuré, dossier]. Intervalle de confiance à 95 % : de 0,25 % à 44,5 % [calcul]. Dix trades donnent donc une fourchette très large. Entre les deux valeurs en jeu, ils penchent nettement : 6,4 fois plus probables sous 13,1 % que sous 37 % [calcul]. Je ne connais pas l'origine du seuil de 37 %. Un pari « tout vendu à x2, ou perte de 60 % » sans frais est à l'équilibre à 37,5 % [calcul]. Avec 3 % de frais aller-retour [mesuré, dossier] : 39,4 % [calcul]. Dans ce même modèle simple, avec 13,1 % de x2, les autres trades doivent perdre moins de 11,6 % en moyenne pour être à l'équilibre [calcul]. Le robot réel vend par paliers : ce chiffre est un repère, pas une mesure.

**Changement proposé.**
1. Remplacer le critère « taux de x2 » par **l'espérance nette par trade, en unités de mise**. On la calcule en rejouant les vraies règles de sortie, frais compris, avec un intervalle de confiance.
2. Publier à côté : le taux de stops touchés, le résultat moyen des trades qui ne font pas x2, et l'espérance sans le meilleur trade.
3. Écrire les critères de réussite et de rejet dans un fichier daté **avant** de regarder les résultats.
4. Réentraîner le score sur ce résultat net, pas sur « x2 touché ».
5. Comparer à un témoin tiré au hasard (section 6).

**Pourquoi.** C'est le seul chiffre qui dit si le robot gagne.

**Risque.** Le critère honnête peut montrer qu'aucune version du score ne gagne. C'est une information. Il demande aussi plus de trades : c'est le rôle du Témoin.

### B2 — Les sorties ne sont surveillées que toutes les 15 minutes

**Problème.** Le robot tourne par cycle de 15 minutes [mesuré, dossier]. `bot.py`, `manage_position` n'évalue donc le stop, les paliers de gain et le stop suiveur que 4 fois par heure [calcul]. `do_sell` le dit : une vente qui échoue « sera réessayée au prochain cycle ». Un jeton de ce type peut s'effondrer entre deux passages. Une pointe brève à x2 n'est jamais vue. Le backtest compte les x2 sur des bougies horaires : il compte des pointes que le robot ne peut pas attraper [hypothèse — à mesurer en papier : x2 vu à un passage du robot, contre x2 touché par le plus haut de la bougie].

**Changement proposé.** Une petite boucle « sentinelle », séparée du cycle d'achat. Elle ne fait que surveiller et vendre les positions ouvertes, par exemple toutes les 30 secondes [hypothèse de réglage]. Elle applique exactement les mêmes règles de sortie. Si une vente échoue, elle réessaie tout de suite. Elle respecte `KILL_ALL`. Un seul verrou empêche la sentinelle et le cycle principal d'agir en même temps.

**Pourquoi.** Deux positions, un devis chacune toutes les 30 secondes : 4 appels par minute, pour 30 permis sans clé chez Jupiter [mesuré : developers.jup.ag/docs/portal/migration, 0,5 requête par seconde, 05/12/2026 00:30] [calcul]. C'est gratuit. Par temps calme, le gain est modeste : avec une agitation de 12 % par heure [exemple construit], une surveillance toutes les 15 minutes dépasse le stop de 3,5 % du prix en moyenne [calcul, hors chutes brutales]. Le vrai gain est dans les chutes brutales et les ventes ratées.

**Risque.** Plus d'appels. Double vente si le verrou est mal fait. Ne change ni les seuils de sortie ni les plafonds. Si une boucle de vente rapide existe déjà hors du dossier, ce point tombe (à vérifier).

### B3 — Une position invendable n'est jamais comptée comme perte

**Problème.** Quand un jeton s'effondre et que Jupiter ne donne plus de devis, deux chemins sont possibles dans `bot.py`. Soit `manage_position` renvoie « valeur INCONNUE ce cycle » et ne fait rien. Soit `do_sell` lève une exception au moment du devis. Dans les deux cas la position reste ouverte. Or `guard.record_trade` n'est appelé que lorsque `pos["tokens_raw"] <= 0` (`do_sell`). Conséquences : la pire perte possible n'entre jamais dans la perte réalisée ; le disjoncteur définitif à −30 $ ne la voit pas ; la place reste occupée sans alerte. À vérifier : `position_value_usd`, et si la boucle qui appelle `manage_position` attrape l'exception position par position. Sinon une position invendable empêche aussi de gérer l'autre.

**Changement proposé.** Une règle écrite de « passage en perte ». Si une position est invendable ou sans valeur pendant une durée fixée, par exemple 24 heures [hypothèse de réglage], et si une seconde source confirme que la liquidité a disparu, alors : perte réalisée = coût restant, appel à `record_trade`, entrée dans l'audit, alerte. Les jetons restent dans le portefeuille. S'ils redeviennent vendables, la vente est comptée comme une récupération.

**Pourquoi.** Le disjoncteur doit voir d'abord les pires pertes. **Risque.** Passer en perte à tort pendant une panne d'API : d'où la double condition, et le fait de ne rien détruire.

### B4 — La requête de vente ne suit pas la documentation de Jupiter

**Problème.** `bot.py`, `jupiter_swap_tx`, côté vente, envoie à la fois `jitoTipLamports` (un pourboire) et `priorityLevelWithMaxLamports` (des frais de priorité). La documentation dit : on peut utiliser l'un **ou** l'autre, « not both at the same time ». Pour avoir les deux, il faut une autre adresse de la même API (`/swap-instructions`). Et le pourboire « has to be used together with a connection to a Jito RPC » : il ne sert que si la transaction part par un serveur Jito [mesuré : developers.jup.ag/docs/api-reference/swap/v1/swap, 05/12/2026 00:29]. Donc l'un des deux réglages est probablement ignoré [hypothèse — à tester : construire une vente sans la signer, puis lire ses instructions]. Si c'est la priorité qui saute, les ventes partent sans priorité quand le réseau est chargé.

**Ce qui tempère.** `buy_block_reason` interdit le réel tant qu'une vente test n'est pas prouvée, et un achat réel a eu lieu. Une vente avec cette requête a donc sans doute déjà réussi (à vérifier : `exit_proven` et `REQUIRE_PROVEN_EXIT`). Le défaut ne casse pas la vente par temps calme. Il la fragilise quand elle compte.

**Autre fragilité.** La même page dit que cette API n'est plus maintenue activement et qu'elle est remplacée par « Swap V2 ». L'ancienne adresse gratuite `lite-api.jup.ag` sera retirée, avec une limite abaissée peu à peu [mesuré : developers.jup.ag/docs/portal/migration, 05/12/2026 00:30]. Je ne sais pas quelle adresse le robot utilise (à vérifier).

**Changement proposé.**
1. Ventes : une seule voie claire. Priorité seule par le serveur habituel. Ou pourboire seul, envoyé au point d'entrée public de Jito : gratuit, sans clé, 1 requête par seconde, pourboire minimum de 1 000 lamports, et une option `bundleOnly=true` qui évite de payer une transaction échouée [mesuré : docs.jito.wtf/lowlatencytxnsend, 05/12/2026 00:30]. Le pourboire actuel de 20 000 lamports [mesuré, dossier] suffit. Ou les deux, par `/swap-instructions`.
2. Sorties d'urgence : glissement élargi par paliers au lieu d'un plafond fixe de 400 points de base [mesuré, dossier]. Aujourd'hui, une sortie d'urgence qui échoue attend le cycle suivant.
3. Préflight : un contrôle « devis et construction d'une vente », et une adresse de secours (`api.jup.ag` sans clé).

**Pourquoi.** La sortie est la seule chose qui doit marcher à coup sûr. À cette taille, le vol par d'autres robots n'est pas le sujet : 1,5 % de glissement sur une vente de 15 $ fait 0,23 $ [calcul]. Le sujet est que la vente arrive.

**Risque.** Un glissement large peut vendre plus bas que nécessaire ; la perte reste bornée par la position. Cela demande une borne propre aux ventes d'urgence dans le garde : décision humaine. L'envoi par Jito seul peut prendre plus de temps [hypothèse — à mesurer].

### B5 — Des services gratuits peuvent rendre le robot aveugle sans alerte

**Problème.**
1. **La liste des gros détenteurs est coupée sur les serveurs publics de Solana.** La documentation dit : « The public mainnet, devnet, and testnet endpoints turn this method off » (les serveurs publics désactivent cette méthode) [mesuré : solana.com/docs/rpc/http/gettokenlargestaccounts, 05/12/2026 00:31]. `veto.py`, `coordinated_holders_veto` refuse l'achat si cet appel échoue. Si le robot utilise le serveur public, **aucun achat n'est possible**. Un achat a eu lieu le 3 décembre à 22:05 [mesuré, dossier]. Donc soit le serveur est un autre fournisseur, soit ce veto a été ajouté après. À vérifier vite : avec deux places prises, personne ne verrait la panne.
2. **GeckoTerminal sans clé a une limite basse**, et sa page dit que cet accès ne convient pas aux interrogations programmées (« not suitable for production workloads, scheduled polling ») [mesuré : docs.coingecko.com/docs/keyless-public-api, 05/12/2026 00:30]. Le chiffre exact est en conflit : j'ai lu « ~5 calls/min » trois fois (00:30, 00:31, 01:01) ; le relecteur indépendant a lu « ~10 calls/min » deux fois (vers 00:50). L'outil de lecture résume les pages, je ne peux pas trancher. `bot.py`, `candidates` enchaîne au moins 3 appels, plus un par DEX de sa liste, à 0,25 seconde d'intervalle. Les échecs sont avalés par `tente` (une ligne « ÉCHEC » au journal). Quand un achat est possible, `try_buy` demande ensuite des bougies, et un graphique illisible vaut refus. Le robot peut donc refuser de bons candidats parce que le quota est épuisé [hypothèse — compter les lignes « ÉCHEC GeckoTerminal » et « illisible » du journal].
3. **Jupiter** : voir B4.

**Changement proposé.** À chaque cycle, écrire un compteur par service : appels, refus pour limite, refus par étape. Afficher sur le tableau de bord « chaîne d'achat complète : OK ou KO », avec l'heure du dernier cycle où graphique, RugCheck, détenteurs et devis ont tous répondu. Étaler les appels GeckoTerminal sur le cycle. Garder en mémoire les bougies horaires. Pour les détenteurs, une seconde source gratuite existe : le rapport complet de RugCheck donne les plus gros détenteurs avec leur part de l'offre, leur propriétaire et un indicateur « initié » [mesuré : api.rugcheck.xyz, rapport du jeton BONK, 05/12/2026 00:31].

**Pourquoi.** Un refus par panne et un refus par jugement ne se distinguent pas aujourd'hui. **Risque.** Aucun pour l'argent. Étaler les appels rallonge le cycle.

### B6 — Le fichier d'autorisation daté n'apparaît pas dans le garde (à vérifier)

**Problème.** Vos règles disent : « le réel n'ouvre qu'avec un fichier d'autorisation daté lu par `guard.py` ». Dans les extraits, ni `validate_config` ni `buys_allowed` ne lisent un tel fichier. L'extrait est peut-être incomplet.

**Changement proposé.** Si le contrôle manque : dans `buys_allowed`, refuser tout achat sans fichier d'autorisation valide (date de début, date de fin, plafond rappelé). Les ventes restent toujours permises.

**Pourquoi.** C'est une de vos limites dures. Elle doit être appliquée par le code. **Risque.** Un fichier expiré bloque les achats : c'est le but.

---

## 4. Points importants

### I1 — Le score n'est peut-être pas calculé en réel comme en backtest (à vérifier)

**Problème.** `edge.py`, `features` dit travailler « à la clôture de la bougie ». Je n'ai pas vu `edge_gate`, qui lui fournit les bougies. Quatre écarts possibles.
- **Bougie en cours.** Si la bougie de l'heure en cours est transmise, le volume récent est sous-estimé. Avec un volume horaire identique, `vol_surge` passe de 1,00 à 0,71 quand la dernière bougie n'a que 7 minutes [exemple construit, reproduction P3].
- **Trous.** GeckoTerminal ne renvoie pas les heures sans échange, sauf avec l'option `include_empty_intervals` [mesuré : docs.coingecko.com/reference/pool-ohlcv-contract-address, 05/12/2026 00:29]. `cl[i-24]` peut alors dater de 48 heures au lieu de 24 [exemple construit, reproduction P5].
- **Âge.** `age_h` vaut le nombre de bougies reçues, pas l'âge du pool. Avec la limite par défaut de 100 bougies [mesuré, même page], il plafonne à 0,138 au lieu de 1 [calcul, reproduction P4].
- **Ordre.** L'exemple de la documentation liste les bougies de la plus récente à la plus ancienne [mesuré, même page]. `features` et `vol_5m` supposent l'ordre inverse.

**Changement proposé.** Écarter la bougie en cours. Vérifier que les 31 dernières bougies couvrent 31 heures, sinon refuser (`features` ne répond pas sous 31 bougies [mesuré, dossier : `if i < 30`]). Calculer l'âge avec la date de création du pool. Vérifier l'ordre. Ne pas activer les intervalles vides sans précaution : ils arrivent avec un volume nul, et `features` divise par une médiane de volumes (`base`) qui peut alors valoir zéro.

**Pourquoi.** Un modèle ne vaut que si ses entrées sont les mêmes à l'entraînement et en service. **Risque.** Les scores changent : refaire le backtest avant de comparer.

### I2 — Une transaction inscrite mais échouée peut fausser l'état (à vérifier)

**Problème.** `bot.py`, `do_sell` calcule `LAST_SALE["ok"]`, mais retire les jetons de l'état sans tester `d["err"]` ni `d["token_delta_raw"] == -raw`. Si `sign_and_send` ne lève pas d'erreur pour une transaction échouée, la position disparaît de l'état alors que les jetons sont là, avec une fausse perte. Si la relecture de la chaîne manque (`d` vide), la vente est comptée sur le devis. Côté achat, `try_buy` fait de même : la position est créée d'après le devis, et un solde nul (`got == 0`) ne corrige rien.

**Changement proposé.** Avant toute écriture comptable : si la transaction porte une erreur, ou si la variation de jetons n'est pas celle attendue, lever une exception. Marquer « à réconcilier » toute écriture faite sur un devis.

**Pourquoi.** L'état doit suivre la chaîne, jamais l'inverse. **Risque.** Nul sur l'argent.

### I3 — Le disjoncteur juge sur de mauvaises données

**Problème.**
- `do_sell` passe à `record_trade` le résultat de la **dernière tranche**. Une position qui gagne 4,50 $ au total, mais dont la dernière tranche perd 0,50 $, est comptée comme une perte [exemple construit, reproduction P6].
- La perte cumulée vient de `st["realized_usd"]`, un fichier d'état. L'arrêt définitif tient dans `breaker.json`, qu'il suffit de supprimer pour réarmer. Si ce fichier est perdu ou illisible, tout dépend de `_load` (à vérifier : il doit bloquer, pas repartir de zéro).

**Changement proposé.** Passer le résultat de la position entière. Recalculer la perte cumulée et l'arrêt définitif à partir du journal d'audit chaîné. Fichier absent ou illisible = achats bloqués.

**Pourquoi.** Un garde-fou ne doit pas dépendre d'un fichier qu'un incident remet à zéro. **Risque.** Un journal d'audit abîmé bloque les achats : acceptable.

### I4 — Deux robots en même temps (à vérifier)

**Problème.** `boucle_reel.sh` lance le cycle, `watchdog.sh` le surveille. Si le second relance pendant qu'un cycle lent tourne encore, deux processus lisent le même état. `guard.intent_begin` lit puis écrit sans verrou.

**Changement proposé.** Un verrou exclusif autour du cycle entier (commande `flock`), et des fichiers écrits en une seule opération (écrire à côté, puis renommer).

**Pourquoi.** L'anti double-achat suppose un seul acteur. **Risque.** Un verrou resté pris bloque le robot : prévoir une durée maximale.

### I5 — Le veto des détenteurs coordonnés mesure la mauvaise part

**Problème.** `veto.py`, `_coord_share` divise par la somme des 20 plus gros comptes, pas par l'offre totale. La liste contient le coffre du pool. Pour trois comptes pesant ensemble 9,0 % de l'offre, le code calcule 40,5 % sans le coffre et 19,1 % avec [exemple construit, reproduction P2]. Le veto dépend donc d'un détail sans rapport avec le risque. L'appel renvoie des comptes de jetons, pas leurs propriétaires [mesuré : solana.com, même page que B5].

**Changement proposé.** Diviser par l'offre totale, retirer les coffres de pool, regrouper par propriétaire, puis recaler le seuil. Le rapport complet de RugCheck fournit déjà ces trois données (voir B5).

**Pourquoi.** Un veto doit mesurer une part de l'offre. **Risque.** Le seuil actuel ne vaudra plus : le recaler sur des cas mesurés.

### I6 — Le veto RugCheck laisse passer des alertes et lit des champs absents

**Problème.** `veto.py`, `rugcheck_veto`.
- Le niveau d'un risque (`level`) n'est pas lu quand le risque a un nom. Seuls certains mots déclenchent le veto.
- Le résumé de RugCheck ne renvoie que `tokenProgram`, `tokenType`, `risks`, `score`, `score_normalised`, `lpLockedPct` [mesuré : api.rugcheck.xyz, résumé du jeton BONK, 05/12/2026 00:31]. Si le robot interroge ce résumé, les contrôles `rugged` et « initiés » ne se déclenchent jamais (à vérifier : la valeur de `RUG`).
- `graphInsidersDetected` est comparé à un seuil en pourcentage. De mémoire, c'est un nombre de comptes [hypothèse — lire une réponse complète]. La suite de « ou » fait que `totalInsiderPct` n'est lu que si les deux champs précédents sont vides.
- Le seuil de 5 000 porte sur le score brut, sans échelle connue. BONK a un score brut de 101 et un score normalisé de 7 [mesuré, même source]. Une branche du code ne fait rien (`pass`).

**Changement proposé.** Refuser tout risque de niveau « danger ». Utiliser le score normalisé. Interroger le rapport complet, et vérifier l'unité de chaque champ sur une réponse réelle.

**Pourquoi.** Le veto doit lire ce que la source dit vraiment. **Risque.** Plus de refus, donc moins de trades.

### I7 — Le veto Jito n'a pas de sens défini

**Problème.** `veto.py`, `jito_bundle_veto` cherche les mots « bundle » ou « tip » dans une réponse quelconque. Le code le dit lui-même : « crude ». Rien ne montre qu'il détecte quoi que ce soit.

**Changement proposé.** Compter dans l'audit combien de fois il a répondu et combien de fois il a refusé. S'il ne répond jamais, le retirer et l'écrire.

**Pourquoi.** Un veto décoratif donne une fausse assurance. **Risque.** Nul.

### I8 — Quatre chemins laissent passer quand la donnée manque

**Problème.** La règle « illisible = refus » a quatre trous visibles.
- `rugcheck_veto` : une réponse lisible mais vide, ou qui ne contient qu'un message d'erreur, ne déclenche rien. Le veto renvoie « rien à signaler ».
- `_coord_share` : moins de 4 comptes reçus → aucun contrôle.
- `honeypot_check` : pour un jeton Token-2022 dont les données ne sont pas décodées (`data` qui n'est pas un dictionnaire), aucune extension n'est contrôlée.
- `edge.py`, `size_tier` : si la volatilité sur 5 minutes manque (`sigma_5m` absent), la règle « rester hors marché » ne peut pas jouer. Or elle manque justement quand GeckoTerminal ne répond pas (B5). À vérifier : `edge_gate` refuse peut-être dans ce cas.

**Changement proposé.** Dans les quatre cas, refuser, avec une raison écrite au journal.

**Pourquoi.** C'est la règle que le robot s'est donnée. **Risque.** Plus de refus les jours de panne : voulu.

### I9 — Les seuils d'entrée servent aussi de signal de sortie (à vérifier)

**Problème.** `manage_position` relance `A.analyser` avec les seuils par défaut et vend tout si le verdict est « DANGER ». Si un critère d'entrée (forte variation sur 24 heures, top 10 au-dessus d'un seuil) peut donner « DANGER », le robot vendra un gagnant parce qu'il monte.

**Changement proposé.** Lister ce qui produit « DANGER » et n'y garder que des signaux de sécurité.

**Pourquoi.** Une règle d'entrée n'est pas une règle de sortie. **Risque.** Sortir plus tard d'un vrai danger si la liste est trop courte.

### I10 — Les comptes sont en dollars, le portefeuille est en SOL

**Problème.** Le multiple d'une position est calculé en dollars (`manage_position`, `mult`). SOL a perdu entre 16,7 % et 21,4 % en 24 heures selon la lecture [mesuré : api.jup.ag/price/v3 ; 54,51 $ au bloc 477553182, lu par moi à 00:31 ; 57,37 $ au bloc 477565934, lu par le relecteur à 00:55 ; l'outil de lecture peut servir une copie ancienne]. Un jeton stable face à SOL s'affiche alors entre x0,79 et x0,83 [calcul]. Le stop peut se déclencher, alors que vendre le jeton contre du SOL ne protège de rien. Le prix d'entrée utilise la mise nominale, pas le SOL réellement dépensé (`try_buy`, `entry_unit_usd`).

**Changement proposé.** Garder la mise en dollars (c'est la règle). Enregistrer le coût en SOL lu sur la chaîne. Calculer multiples et sorties en SOL. Garder le disjoncteur à −30 $ [mesuré, dossier] en dollars.

**Pourquoi.** Une sortie doit réagir au jeton, pas au cours de SOL. **Risque.** Quand SOL chute, la perte en dollars est réelle : le disjoncteur en dollars la couvre.

### I11 — La sélection gaspille son quota

**Problème.** `bot.py`, `candidates` : au-delà de 80 candidats, les « nouveaux pools » passent en premier. Or le filtre exige un pool d'au moins 24 heures [mesuré, dossier] et `features` exige 31 bougies horaires. La plupart de ces candidats prioritaires seront refusés. Le reste est trié par volume : les sources qui ne donnent pas de volume passent en dernier, contre le commentaire « mélange de sources ». À vérifier : le robot achète-t-il le premier candidat qui passe, ou le meilleur score du cycle ?

**Changement proposé.** Écarter avant le plafond de 80 [mesuré, dossier] tout pool de moins de 31 heures. Classer les candidats admis par score et n'acheter que le premier.

**Pourquoi.** Le quota d'appels est la ressource rare (B5). Le backtest classe par score : le réel doit faire de même. **Risque.** Change quel jeton est acheté : mesurer d'abord en papier.

### I12 — Le garde ne valide pas toutes les clés d'argent

**Problème.** `validate_config` contrôle `BUDGET_USD_MAX`, mais `bot.py` utilise `BUDGET_USD`. Les clés `SELL_SLIPPAGE_BPS`, `SELL_SLIPPAGE_EMERGENCY_BPS`, `TAKE_PROFIT_LADDER`, `TRAILING_*`, `TIME_EXIT_*`, `LIQ_COLLAPSE_RATIO`, `MIN_SELL_USD` n'apparaissent pas dans l'extrait. `STAKES_USD` n'est contrôlé que comme un ensemble de valeurs : un tableau inversé (risque fort → 15 $) passerait. La borne haute de `STOP_LOSS_MULT` est 0,95 [mesuré, dossier] : un stop à −5 % serait accepté, alors que vos règles excluent un stop fixe serré.

**Changement proposé.** Valider toutes ces clés, vérifier l'ordre des mises par niveau de risque, vérifier que les paliers de vente ne dépassent pas 100 %, abaisser la borne haute du stop.

**Pourquoi.** Une faute de frappe dans une clé non validée passe en silence. **Risque.** Une configuration aujourd'hui acceptée peut être refusée au démarrage : voulu.

### I13 — Le plafond de 60 $ est un plafond d'engagement simultané

**Problème.** `guard.clamp_stake` refuse si « engagé + mise » dépasse 60 $. Avec 2 positions de 15 $ au plus, l'engagement ne dépasse jamais 30 $ [calcul, reproduction P7, si `committed_usd` est le coût des positions ouvertes — à vérifier]. Cette condition ne peut donc pas se déclencher. La vraie limite de perte cumulée est le solde du portefeuille et le disjoncteur à −30 $.

**Changement proposé.** Ne pas toucher au plafond. Écrire ce qu'il borne, ajouter un test qui le prouve, et ajouter un contrôle lu sur la chaîne : total déposé sur le portefeuille jetable ≤ 60 $ [mesuré, dossier].

**Pourquoi.** Savoir quelle règle protège quoi. **Risque.** Nul.

### I14 — Le test anti-piège est un devis, pas une exécution

**Problème.** `honeypot_check` demande un devis de revente. Un devis prouve qu'une route existe, pas que le transfert passe.

**Changement proposé.** Après l'achat, à chaque passage de la sentinelle, construire la vente complète et la **simuler** sur le serveur Solana (appel `simulateTransaction`, sans signature, donc sans clé). Si la simulation échoue : alerte et sortie d'urgence. Avant l'achat, simuler aussi l'achat.

**Pourquoi.** C'est gratuit, et c'est le contrôle le plus proche du réel. **Risque.** Fausses alertes si le serveur public limite cet appel [hypothèse — à mesurer en papier].

### I15 — Le protocole du backtest

**Problème.** Le dossier le dit : biais de survie, pas de séparation stricte dans le temps, seuils réglés en partie sur le même échantillon. S'y ajoutent B1 et B2.

**Changement proposé.** Découper par dates : apprentissage, validation, test final ouvert une seule fois. Noter le nombre de variantes essayées. Construire l'univers au fil de l'eau avec le journal du robot (tous les candidats vus, y compris ceux qui meurent).

**Pourquoi.** Sans cela, 13,1 % [mesuré, dossier] est un plafond optimiste. **Risque.** Les chiffres baisseront probablement.

---

## 5. Points mineurs

Chaque ligne : problème, changement, pourquoi, risque.

- **M1 — Raison du veto tronquée.** `rugcheck_veto` : `", ".join(...)[:3]` coupe le texte à 3 caractères ; le journal écrit « RugCheck : Top » [exemple construit, reproduction P1]. Changement : couper la liste, pas le texte. Pourquoi : l'audit perd la raison du refus. Risque : nul.
- **M2 — Ordre des contrôles.** `try_buy` estime les frais avant de tester `dec is None`. Changement : tester décimales et prix d'abord. Pourquoi : éviter une erreur de cycle inutile. Risque : nul.
- **M3 — Urgence détectée par des mots.** `do_sell` choisit le glissement en cherchant « rouge » ou « stop dur » dans un texte. Changement : un code de raison. Pourquoi : un stop suiveur en pleine chute n'est pas traité comme urgent. Risque : nul.
- **M4 — Un seul palier de gain par cycle.** `manage_position` sort après le premier palier. Changement : vendre en une fois tous les paliers atteints. Pourquoi : moins de transactions ; avec 4 ventes [exemple construit], les frais fixes font au plus 1,10 % d'une mise de 5 $ [calcul]. Risque : nul.
- **M5 — Les ventes semblent consommer le quota d'achats du jour.** `do_sell` appelle `count_trade` (à vérifier : ce que compte `trades_today`). Changement : compter les achats seuls. Pourquoi : une position à plusieurs paliers épuise le quota. Risque : plus d'achats par jour ; décision humaine.
- **M6 — Fichier d'intention.** `intent_end` efface un fichier illisible au lieu de bloquer. `jupiter_swap_tx` est appelé après `intent_begin` : une panne passagère laisse une intention ouverte. Changement : bloquer sur fichier illisible ; construire la transaction avant d'ouvrir l'intention. Pourquoi : éviter un blocage sans cause réelle. Risque : nul.
- **M7 — Erreur non attrapée.** `try_buy` : le second `clamp_stake` n'est pas protégé ; `size_tier` renvoie telle quelle une mise hors paliers. `validate_config` : une mise non numérique lève une erreur d'un autre type. Changement : attraper et refuser proprement. Pourquoi : un refus net vaut mieux qu'un cycle en erreur. Risque : nul.
- **M8 — Stop suiveur selon la volatilité non utilisé.** `edge.trail_frac` existe ; `manage_position` lit un pourcentage fixe (à vérifier). Changement : garder un seul des deux. Pourquoi : du code mort trompe le lecteur. Risque : change les sorties, à mesurer.
- **M9 — Tête du journal d'audit non ancrée.** Changement : envoyer la dernière empreinte au tableau de bord à chaque cycle. Pourquoi : sans témoin extérieur, une coupure de la fin du journal ne se voit pas. Risque : nul.
- **M10 — Cas limites.** `features` : `max()` sur une liste vide si les 6 dernières ouvertures sont nulles. `buy_block_reason` : le plafond de perte en pourcentage du dépôt est ignoré si `deposited_usd` manque. `candidates` : la variation sur 1 heure peut être rangée dans `chg24`. Changement : cas explicites. Pourquoi : pas de surprise. Risque : nul.
- **M11 — Résultats par source.** Les « boosts » DexScreener sont de la promotion payée par les projets. Changement : écrire la source de chaque candidat dans l'audit. Pourquoi : savoir si une source amène de mauvais candidats [hypothèse — à mesurer]. Risque : nul.
- **M12 — Envoi des gains tranche par tranche.** `do_sell` envoie chaque gain au portefeuille principal dès la vente ; les pertes restent. Le capital du robot ne peut que baisser, même à résultat nul. Changement possible : envoyer à la clôture de la position. Pourquoi : garder plus longtemps de quoi miser. Risque : les gains restent exposés plus longtemps. C'est votre règle : décision humaine.
- **M13 — « Liquidité effondrée » répète en partie le stop.** Dans un pool classique, la liquidité suit la racine du prix du jeton en SOL, multipliée par le cours de SOL [calcul]. Un prix divisé par 4 divise la liquidité par 2 sans aucun retrait [calcul]. Changement : comparer à cette valeur attendue. Pourquoi : détecter un vrai retrait. Risque : formule fausse pour les pools à liquidité concentrée, à exclure.
- **M14 — Poids du score non tracés.** `score` relit le fichier de poids à chaque appel. Changement : écrire l'empreinte de ce fichier dans l'audit. Pourquoi : pouvoir rejouer une décision. Risque : nul.
- **M15 — Pas de limite de durée au-dessus de x1,2.** La sortie au temps ne joue que sous `TIME_EXIT_MIN_MULT`. Une position qui stagne entre ce seuil et celui du stop suiveur occupe sa place sans limite. Changement : une durée maximale. Pourquoi : libérer la place. Risque : vendre un gagnant lent.
- **M16 — Mode simulation sans anti double-achat.** Dans `try_buy`, le contrôle « position déjà existante » n'est fait qu'en réel. Changement : le faire aussi en simulation. Pourquoi : un second achat du même jeton écrase la position simulée. Risque : nul.

---

## 6. La fonctionnalité signature : « Le Témoin »

**En une phrase.** Chaque fois que le robot choisit un jeton, un autre jeton est tiré au sort parmi ceux qui passent les mêmes contrôles de sécurité ; les deux sont suivis sur le papier, et un test exact dit si le score fait mieux que le hasard.

**Pourquoi c'est la pièce qui manque.** Aujourd'hui, un bon résultat peut venir du score, de la chance, ou du simple fait que les jetons agités touchent plus souvent x2 (B1). Sans groupe témoin, on ne peut pas trancher. Et le réel donne peu de trades : 2 places seulement, tenues parfois plusieurs jours.

**Comment il marche.**
1. **Des paires.** Quand un jeton passe toute la chaîne du robot (verdict « PROPRE », score, veto, test de revente), il entre dans le bras « robot », même si les plafonds bloquent l'achat réel. Au même cycle, un jeton entre dans le bras « témoin ».
2. **Même porte de sécurité.** Le témoin est tiré parmi les jetons « PROPRE » du cycle. Il passe ensuite les mêmes veto et le même test de revente. S'il est refusé, on tire le suivant, 3 essais au plus. Seul le score est ignoré.
3. **Tirage reproductible.** Le choix est calculé avec la dernière empreinte du journal d'audit, le numéro de l'heure et la liste triée des jetons admis. Ces trois entrées et le résultat sont écrits dans l'audit avant d'agir. Le code ne peut pas orienter le tirage, et un tiers peut le refaire. Limite : celui qui tient la machine tient aussi le journal.
4. **Prix exécutables.** L'entrée est un devis d'achat Jupiter pour 5 $, le plus petit palier [hypothèse de réglage]. La valeur est un devis de revente à chaque passage. Les frais et l'impact de prix sont donc compris. Les sorties rejouent les règles du robot, dans un fichier d'état séparé.
5. **Un juge écrit d'avance.** Mesure : résultat net du robot moins résultat net du témoin, par paire, en unités de mise. Lectures à 40, 80 et 160 paires, comptées dans l'ordre d'entrée, quand toutes les paires du lot sont closes. Test exact par changement de signe, jour par jour (jour d'entrée, heure de Paris). Pas de verdict sous 8 jours. Seuil de 1,67 % par lecture, pour 5 % de risque de faux verdict au total [calcul]. Le premier verdict tranché est définitif.

**Ce qu'il affiche.** Une ligne sur le tableau de bord : « Témoin, 80 paires, 8 jours : robot X, hasard Y, écart Z. Score : DÉMONTRÉ, NON DÉMONTRÉ ou RÉFUTÉ. » Plus, à titre indicatif : la médiane, la part de trades gagnants, la moyenne sans le meilleur trade, et l'écart entre papier et réel pour les trades faits des deux façons.

**Ce qu'il ne touche pas.** Aucun portefeuille, aucune clé, aucun plafond, aucun veto. Il ne peut autoriser aucun achat. Si vous le décidez, il peut devenir un veto de plus : « score RÉFUTÉ → achats suspendus ».

**Ce qu'il coûte.** Des appels gratuits seulement : Jupiter, RugCheck, serveur Solana. Je propose un plafond de 20 paires ouvertes, soit 40 devis par cycle, étalés sur 4 minutes à 10 appels par minute [calcul]. Règle de priorité : les ventes réelles et la sentinelle passent toujours avant. Si le quota manque, le Témoin saute des paires. Le coût réel reste à mesurer : rejouer les contrôles de sécurité des positions fantômes ajoute des appels que je n'ai pas chiffrés.

**Délai.** Au rythme de la simulation, 10 jetons admis par jour [mesuré, dossier] : première lecture utile après 8 à 10 jours, dernière après 16 à 18 jours [calcul, si ce rythme tient].

**Ce qu'il peut voir, et ce qu'il ne verra pas.** Mesuré par simulation, à 10 paires par jour, sur 400 mondes [calcul, `preuves/autotest.out`] :
- Sans écart réel, il rend un faux verdict dans 0,5 % à 5,5 % des mondes selon le cas, pour 5 % visé [calcul].
- Robot à 13,1 % de x2 contre témoin à 1,8 % : « DÉMONTRÉ » dans 85,0 % des mondes à 160 paires [calcul].
- Robot à 25 % contre témoin à 6,4 % : 95,0 % [calcul].
- Robot à 13,1 % contre témoin à 6,4 % : 23,5 % seulement [calcul]. Un petit avantage ne se verra pas en 160 paires. Le verdict sera « NON DÉMONTRÉ », ce qui ne veut pas dire « nul ».

**Preuve.** Le cœur est dans `signature/temoin_reference.py` : tirage, fiche d'audit, juge. Commande : `python3 temoin_reference.py --autotest`. Sortie : 18 contrôles sur 18 passent [mesuré : `preuves/autotest.out`, 05/12/2026 01:03]. Ce fichier est une référence à part. Il n'est branché sur rien.

**Limites.** Le papier suppose que chaque devis s'exécute : les niveaux sont optimistes pour les deux bras, l'écart l'est moins. Le Témoin mesure la valeur du score, pas celle des filtres de sécurité, ni la rentabilité. Le test suppose que les jours sont indépendants. La première version du juge était fausse (trop de faux verdicts) : la relecture indépendante l'a montré, je l'ai réécrit. Le branchement sur le robot reste à écrire, et le mode simulation doit d'abord être corrigé (M16). Ce n'est pas à moi de l'appliquer.

---

## 7. Ordre conseillé

1. **Mesurer avant de changer.** Faire les vérifications de la section 8. Ajouter les compteurs par service (B5).
2. **Fiabiliser la sortie.** B4, B2, I2, I14. D'abord en papier.
3. **Rendre les pertes visibles.** B3, I3.
4. **Fermer les trous.** B6, I8, I4.
5. **Installer le Témoin et le critère honnête.** B1 et section 6, avec un fichier de critères daté avant toute lecture.
6. **Aligner le score.** I1, I11, puis nouveau backtest découpé par dates (I15).
7. **Ensuite** : veto (I5 à I7), comptes en SOL (I10), garde (I12, I13), mineurs.

---

## 8. Vérifications à faire par qui a le code

Chaque ligne lève un « à vérifier ». Aucune ne touche au dossier `wallet/`.

1. Fichier d'autorisation : `grep -n -i "autoris" guard.py bot.py` (B6).
2. Adresse Jupiter : `grep -n "jup.ag" *.py` (B4).
3. Serveur Solana : `grep -c "mainnet-beta" *.py config.json`. Ne pas afficher la ligne si l'adresse contient une clé (B5).
4. Échecs de quota : `grep -c "ÉCHEC GeckoTerminal"` et `grep -c "illisible"` sur le journal, par jour (B5).
5. Vente test : valeur de `exit_proven` dans l'état et de `REQUIRE_PROVEN_EXIT` dans la configuration (B4).
6. Boucle de vente rapide : existe-t-il autre chose que le cycle de 15 minutes ? (B2).
7. Exceptions : la boucle qui appelle `manage_position` les attrape-t-elle position par position ? Que renvoie `position_value_usd` sans devis ? (B3).
8. Verrou : `grep -n "flock" boucle_reel.sh watchdog.sh` (I4).
9. Erreur de transaction : dans `sign_and_send`, chercher le test du champ `err` (I2).
10. Disjoncteur : lire `_load` dans `guard.py`, cas du fichier absent (I3).
11. Bougies : dans `edge_gate`, chercher `limit=`, `include_empty_intervals`, l'ordre des bougies, le sort de la bougie en cours, et le cas où les bougies de 5 minutes manquent (I1, I8).
12. Adresse RugCheck : valeur de `RUG` dans `veto.py`, résumé ou rapport complet (I6).
13. Engagement : lire `committed_usd` dans `bot.py` (I13).
14. Verdict « DANGER » : lister ses causes dans `analyser.py` (I9).
15. Ordre d'achat : premier admis ou meilleur score ? (I11). Quota du jour : que compte `trades_today` ? (M5).

---

## 9. Sources

Consultées le 5 décembre 2026 entre 00:28 et 01:02 (Europe/Paris).

- Jupiter, API d'échange : https://developers.jup.ag/docs/api-reference/swap/v1/swap.md
- Jupiter, migration et limites sans clé : https://developers.jup.ag/docs/portal/migration.md
- Jupiter, prix de SOL : https://api.jup.ag/price/v3 (jeton SOL)
- Jito, envoi de transactions : https://docs.jito.wtf/lowlatencytxnsend/
- CoinGecko et GeckoTerminal, accès sans clé : https://docs.coingecko.com/docs/keyless-public-api
- GeckoTerminal, bougies : https://docs.coingecko.com/reference/pool-ohlcv-contract-address.md
- Solana, `getTokenLargestAccounts` : https://solana.com/docs/rpc/http/gettokenlargestaccounts.md
- RugCheck, résumé du jeton BONK : https://api.rugcheck.xyz/v1/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/report/summary
- RugCheck, rapport complet du même jeton : même adresse sans `/summary`.

**Limites de la recherche.** Depuis ma machine, les appels directs aux API de marché sont bloqués par le réseau. J'ai lu les pages avec un outil qui résume et qui peut servir une copie ancienne. Deux conséquences visibles : le conflit sur la limite de GeckoTerminal (B5) et les deux lectures du cours de SOL (I10). Les phrases entre guillemets ont été redemandées mot pour mot. Le relecteur indépendant a relu les mêmes pages et confirmé les citations de Jupiter, Jito, Solana, GeckoTerminal (bougies) et RugCheck. Je n'ai pas pu tester moi-même la requête de vente de B4. Deux constantes viennent de ma mémoire et servent aux calculs de frais et de dépassement : le loyer d'un compte de jeton, 2 039 280 lamports, et la constante 0,5826 [hypothèse — vérifiables par l'appel `getMinimumBalanceForRentExemption(165)` et par l'article de Broadie, Glasserman et Kou, 1997]. Le script d'espérance cité en B1 est `quant-backtest-rigor_scripts_expectancy_ci.py`, à la racine des fichiers du projet.

---

## 10. Mon erreur la plus probable

Certains points « à vérifier » sont peut-être déjà traités dans le code que je n'ai pas vu : une boucle de vente rapide, un verrou, le fichier d'autorisation, un fournisseur de serveur adapté. Dans ce cas B2, B6, I4 et une partie de B5 tombent. Deuxième erreur possible : les limites des services gratuits sont dites « dynamiques », et le comportement réel peut différer du texte ; seul le journal du robot le dira. Troisième : B1 repose sur un modèle de prix sans tendance, qui est une hypothèse. Les points dont je suis le plus sûr sont ceux qui tiennent au seul code cité : B4 (double réglage), I3, I5, I8, I12, M1.
