"""RETEST SANS BIAIS DES SURVIVANTS : mêmes scripts, mêmes règles gelées, deux entrepôts (actuel / actuel + délistés). On compare. Rien n'est modifié dans les règles.
Usage : retest.py entrepot_sans_survivants.npz sortie.txt   (lance : ancrage 365 j, attaque ancrage, régimes/robustesse)"""
import subprocess, sys
out = []
for nom, cmd in (("ANCRAGE (H3 + nombres ronds)", ["python3", "lab/graphiques/humain_graphique.py", sys.argv[1], "/tmp/h.txt"]),
                 ("ANCRAGE attaque", ["python3", "lab/graphiques/attaque_ancrage.py", sys.argv[1]]),
                 ("RÉGIMES robustesse", ["python3", "lab/regimes/robustesse.py", sys.argv[1], "/tmp/r.txt"])):
    r = subprocess.run(cmd, capture_output=True, text=True); out.append(f"=== {nom} ===\n" + r.stdout[-3500:] + r.stderr[-300:])
open(sys.argv[2], "w").write("\n".join(out)); print("\n".join(out))
