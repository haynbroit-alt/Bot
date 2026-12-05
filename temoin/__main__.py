"""Usage : python -m temoin paires.csv   (colonnes : jour,resultat_robot,resultat_temoin)
Rend le verdict du Témoin et l'espérance nette du robot. Lecture seule, aucun réseau."""
import csv, sys
from .core import juge
from .expectancy import resume

def main(argv):
    if len(argv) != 2:
        print(__doc__); return 2
    with open(argv[1], newline="", encoding="utf-8") as f:
        paires = [(r["jour"], float(r["resultat_robot"]), float(r["resultat_temoin"])) for r in csv.DictReader(f)]
    v = juge(paires)
    print("Verdict du Témoin :", v["verdict"], f"({len(paires)} paires)")
    for l in v.get("lectures", []):
        print("  jalon", l["jalon"], "| jours", l["jours"], "| écart moyen", l["ecart_moyen"], "| p =", l["p"], "|", l["verdict"])
    if len(paires) >= 2:
        print("Robot, espérance nette :", resume([p[1] for p in paires]))
        print("Témoin, espérance nette :", resume([p[2] for p in paires]))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
