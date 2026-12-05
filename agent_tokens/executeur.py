"""EXÉCUTEUR : « la machine exécute » seulement après « l'humain autorise » et « la science vérifie ».
État actuel : AUCUN code de transaction réelle n'existe dans ce dépôt (pas de portefeuille, pas de clé, pas de signature). Seul le mode PAPIER (devis Jupiter) est disponible.
Portes obligatoires pour tout futur mode réel : (1) verdict_scientifique.json = PASS sur la règle gelée, (2) autorisation_humaine.json écrite par l'humain (montant max, durée, hash de la règle), (3) stop-loss et plafond de perte quotidien.
Ce fichier refuse tout le reste."""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
def portes():
    try: v = json.load(open(os.path.join(ICI, "verdict_scientifique.json")))
    except Exception: return False, "pas de verdict scientifique"
    if v.get("verdict") != "PASS": return False, f"verdict scientifique = {v.get('verdict')} ({'; '.join(v.get('echecs', []))})"
    try: a = json.load(open(os.path.join(ICI, "autorisation_humaine.json")))
    except Exception: return False, "pas d'autorisation humaine écrite"
    for k in ("montant_max_usd", "perte_max_jour_usd", "hash_regle", "date"):
        if k not in a: return False, f"autorisation incomplète : {k}"
    return True, "portes franchies — mais le mode réel n'est PAS implémenté (aucune clé, aucun portefeuille)"
if __name__ == "__main__":
    ok, msg = portes(); print("EXÉCUTION RÉELLE REFUSÉE :", msg) if not ok else print(msg); sys.exit(0 if ok else 1)
