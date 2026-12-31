"""Contrôle ce que Git va rendre public : ni PDF, ni image ou police tirée d'une source, ni texte non validé, ni clé, ni adresse.

    .venv/bin/python outils/depot.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from correspondance import RACINE

IMAGES_PERMISES = {"docs/images/marque.svg"}
TEXTES = re.compile(r"donnees/([^/]+)/(imprime|calligraphie|maghribi|simple|recherche)(-lettres)?\.(txt|csv)")
ESSAIS = re.compile(r"donnees/[^/]+/essais/.+")
INTERDITS = {
    "une adresse e-mail": re.compile(r"[\w.+-]+@(?!users\.noreply\.github\.com)[\w-]+\.[a-z]{2,}", re.I),
    "un dossier personnel": re.compile(r"/(?:Users|home)/\w+"),
    "une clé": re.compile(r"(?:API_KEY|SECRET|TOKEN|PASSWORD)[ \t]*=[ \t]*[\w-]{6,}|\bgh[pous]_\w{20,}|\bsk-[\w-]{20,}"),
}


def problemes(fichiers, racine=RACINE):
    trouves = []
    for nom in fichiers:
        chemin = racine / nom
        if chemin.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".tif", ".svg", ".ttf", ".otf", ".woff", ".woff2"}:
            if nom not in IMAGES_PERMISES:
                trouves.append(f"{nom} : PDF, image ou police qui peut venir d'une source")
            continue
        if texte := TEXTES.fullmatch(nom):
            fiche = json.loads((racine / "donnees" / texte[1] / "khassida.json").read_text())
            if fiche["textes"].get(texte[2]) != "VALIDE":
                trouves.append(f"{nom} : texte non validé")
        if ESSAIS.fullmatch(nom):
            trouves.append(f"{nom} : essai non validé")
        if Path(nom).name == ".env":
            trouves.append(f"{nom} : réglages personnels")
        contenu = chemin.read_text(errors="replace")
        trouves += [f"{nom} : {quoi}" for quoi, motif in INTERDITS.items() if motif.search(contenu)]
    return trouves


def main():
    commande = ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    fichiers = [f for f in subprocess.run(commande, cwd=RACINE, check=True, capture_output=True, text=True).stdout.split("\0")
                if f and (RACINE / f).exists()]
    if trouves := problemes(fichiers):
        sys.exit("À retirer avant de publier :\n" + "\n".join(f"  {p}" for p in trouves))
    print(f"Dépôt : {len(fichiers)} fichiers, rien d'interdit")


if __name__ == "__main__":
    main()
