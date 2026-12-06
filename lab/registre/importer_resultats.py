"""Inscrit dans le registre chaîné les résultats DÉJÀ obtenus par le laboratoire.
Sens des états ici : PROUVÉ = mesure reproductible par un script daté ; CONJECTURE = non
significatif au seuil global (0.05/270 ≈ 0.00019) ; INCONNU = données insuffisantes ;
CONFLIT = résultats contradictoires. Aucun chiffre n'est inventé : source = fichier du dépôt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from registre import Registre

R = Registre(os.path.join(os.path.dirname(__file__), "registre.jsonl"))
if R.blocs:
    print("registre déjà rempli :", len(R.blocs), "blocs ; tête", R.tete[:16]); sys.exit(0)
L = [
 ("achat_aveugle_jetons_neufs", {"cohorte_temoin": "0/20 gagnants", "moyenne": -0.189}, "CONJECTURE",
  "agent_tokens/etude.py", "mesure réelle mais n=20 : indicatif, pas significatif"),
 ("taux_pieges_jetons_neufs", {"vendables": 25, "testes": 37, "p_piege": 0.32}, "PROUVÉ",
  "agent_tokens/calibration_liq5000_2026-12-05.json", "NO_ROUTES_FOUND vérifié par calibration_erreurs.py ; IC ~18-50 %"),
 ("noms_long_gt10", {"ecart": -0.022, "p": 0.0097}, "CONJECTURE",
  "lab/langage/noms_tokens.py", "non significatif au seuil global 0.00019"),
 ("comportement_HB1_HB5_M1_M5_K1_K5", {"n_avec_issues": "0 à 8"}, "INCONNU",
  "agent_tokens/resultat_comportement_2026-12-06.txt", "données insuffisantes (il faut >=100 pools avec issues)"),
 ("min30_BTC_alts", {"statut": "non significatif au seuil global"}, "CONJECTURE",
  "rapport/REGISTRE_GLOBAL.md", "évaluation prospective 26 semaines à faire"),
 ("indices_sans_survivants", {"index": -0.194, "momentum": -0.385, "trend": -0.038}, "PROUVÉ",
  "lab/survivants/resultat_retest_2026-12-05.txt", "les gains anciens disparaissent sans survivants"),
]
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for a, v, e, s, n in L:
    if e == "PROUVÉ":
        # vérifications rejouées à l'écriture : la source existe et le chiffre est cohérent
        verifs = [("source_existe", lambda val, s=s: os.path.exists(os.path.join(RACINE, s)))]
        if "p_piege" in v:
            verifs.append(("p_piege=1-vendables/testes", lambda val: abs(val["p_piege"] - (1 - val["vendables"] / val["testes"])) < 0.01))
        R.commit_prouve(a, v, verifs, s, n)
    else:
        R.commit(a, v, e, s, n)
print("OK", len(R.blocs), "blocs ; chaîne valide :", R.verifier_chaine(), "; tête", R.tete)
