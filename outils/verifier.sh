#!/bin/sh
# À lancer par qui a le code du robot, dans son dossier. LECTURE SEULE : aucun fichier modifié, wallet/ jamais touché.
# Usage : sh verifier.sh /chemin/vers/memebot
D="${1:-.}"; cd "$D" || exit 1
echo "1 B6 fichier d'autorisation :"; grep -n -i "autoris" guard.py bot.py
echo "2 B4 adresse Jupiter :";        grep -n "jup.ag" ./*.py
echo "3 B5 serveur Solana (NE PAS publier la ligne si elle contient une clé) :"; grep -c "mainnet-beta" ./*.py config.json 2>/dev/null
echo "6 B2 boucle rapide :";           grep -n -i "sentinelle\|sleep" boucle_reel.sh watchdog.sh 2>/dev/null
echo "8 I4 verrou :";                  grep -n "flock" boucle_reel.sh watchdog.sh 2>/dev/null
echo "9 I2 test d'erreur transaction :"; grep -n "\"err\"\|'err'" bot.py
echo "11 I1 bougies :";                grep -n "limit=\|include_empty_intervals" bot.py edge.py
echo "12 I6 RugCheck :";               grep -n "^RUG\|/summary" veto.py
echo "13 I13 engagement :";            grep -n -A6 "def committed_usd" bot.py
echo "Les points 4,5,7,10,14,15 demandent de lire le code ou le journal : voir RAPPORT section 8."
