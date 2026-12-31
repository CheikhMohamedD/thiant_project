"""La seule commande à lancer avant une PR. La même que sur GitHub.

Avec les PDF dans sources/, elle refait aussi le texte, les images et leurs contrôles.

    .venv/bin/python outils/controler.py
"""
import json
import shutil
import subprocess
import sys

from correspondance import RACINE

FICHE = RACINE / "donnees" / "wakana-haqqan" / "khassida.json"


def main():
    pdf_presents = all((RACINE / t["fichier"]).exists() for t in json.loads(FICHE.read_text())["temoins"].values())
    etapes = [["-m", "unittest", "discover", "-s", "essais"]]
    if pdf_presents:
        etapes += [["outils/correspondance.py"], ["outils/texte_imprime.py"], ["outils/verifier.py"], ["outils/lettres.py"]]
        if shutil.which("potrace"):
            etapes.append(["outils/tracer.py", "wakana-haqqan", "31", "1"])
    etapes += [["outils/api.py", "--verifier"], ["outils/site.py"], ["outils/depot.py"]]
    for etape in etapes:
        if subprocess.run([sys.executable, *etape], cwd=RACINE).returncode:
            sys.exit(f"Arrêt : {' '.join(etape)}")
    print("Tout est bon." if pdf_presents else "Tout est bon. Le texte et les images n'ont pas été contrôlés : il faut les PDF.")


if __name__ == "__main__":
    main()
