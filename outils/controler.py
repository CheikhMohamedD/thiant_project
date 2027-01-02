"""La seule commande à lancer avant une PR. La même que sur GitHub.

Pour chaque khassida dont les sources sont dans sources/, elle refait aussi le texte, les images et leurs contrôles.

    .venv/bin/python outils/controler.py
"""
import json
import shutil
import subprocess
import sys

from correspondance import RACINE, fichiers_du_temoin


def etapes_du_texte(fiche):
    """Relier, lire l'imprimé avec l'outil de sa famille, contrôler."""
    nom, imprime = fiche["id"], fiche["temoins"]["imprime"]
    lecture = "texte_unicode" if "police" in imprime else "texte_imprime"
    etapes = [[f"outils/{outil}.py", nom] for outil in ("correspondance", lecture, "verifier")]
    if nom == "wakana-haqqan":  # la seule dont on a étudié les lettres et le tracé
        etapes.append(["outils/lettres.py"])
        if shutil.which("potrace"):
            etapes.append(["outils/tracer.py", nom, "31", "1"])
    if shutil.which("potrace") and any((RACINE / "donnees" / nom / "essais").glob("decoupe-*.json")):
        etapes.append(["outils/police.py", nom])
    return etapes


def main():
    etapes, sans_sources = [["-m", "unittest", "discover", "-s", "essais"]], []
    for chemin in sorted((RACINE / "donnees").glob("*/khassida.json")):
        fiche = json.loads(chemin.read_text())
        if all((RACINE / f).exists() for t in fiche["temoins"].values() for f, _ in fichiers_du_temoin(t)):
            etapes += etapes_du_texte(fiche)
        else:
            sans_sources.append(fiche["id"])
    etapes += [["outils/api.py", "--verifier"], ["outils/site.py"], ["outils/depot.py"]]
    for etape in etapes:
        if subprocess.run([sys.executable, *etape], cwd=RACINE).returncode:
            sys.exit(f"Arrêt : {' '.join(etape)}")
    print("Tout est bon." + (f" Texte et images non contrôlés, il faut leurs sources : {', '.join(sans_sources)}." if sans_sources else ""))


if __name__ == "__main__":
    main()
