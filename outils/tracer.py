"""Transforme un demi-vers calligraphié en contours vectoriels, à partir de la photo d'origine.

Rien n'est dessiné ni inventé : le contour suit l'encre. Il faut potrace (`brew install potrace`).

    .venv/bin/python outils/tracer.py wakana-haqqan 31 1
"""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from correspondance import RACINE, REGLAGES, lignes, verifier_empreinte

AGRANDISSEMENT = 8


def seuil_encre(gris):
    """Seuil d'Otsu : la valeur de gris qui sépare le mieux l'encre du papier."""
    poids = np.bincount(gris.ravel(), minlength=256) / gris.size
    encre, somme = np.cumsum(poids), np.cumsum(poids * np.arange(256))
    ecart = (somme[-1] * encre - somme) ** 2 / (encre * (1 - encre) + 1e-9)
    return int(np.argmax(ecart))


def main(identifiant, beuyit, demi):
    dossier = RACINE / "donnees" / identifiant
    temoin = json.loads((dossier / "khassida.json").read_text())["temoins"]["calligraphie"]
    pdf = RACINE / temoin["fichier"]
    verifier_empreinte(pdf, temoin["sha256"])
    place = next(l for l in csv.DictReader(open(dossier / "correspondance.csv"))
                 if (l["beuyit"], l["hemistiche"]) == (beuyit, demi))
    page, ligne = place["calligraphie_page"], int(place["calligraphie_ligne"])
    sortie = RACINE / "site" / "images" / f"trace-{int(beuyit):03d}-{demi}"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporaire:
        base = Path(temporaire)
        subprocess.run(["pdfimages", "-f", page, "-l", page, "-png", pdf, base / "page"], check=True)
        photo = Image.open(base / "page-000.png").convert("L")
        y = lignes(photo, **REGLAGES["calligraphie"])[ligne - 1]
        zone = photo.crop((0, int(y - 0.05 * photo.height), photo.width, int(y + 0.045 * photo.height)))
        grand = zone.resize((zone.width * AGRANDISSEMENT, zone.height * AGRANDISSEMENT), Image.LANCZOS)
        gris = np.asarray(grand.filter(ImageFilter.GaussianBlur(AGRANDISSEMENT / 4)))
        encre = gris <= seuil_encre(gris)
        Image.fromarray(np.where(encre, 0, 255).astype("uint8")).save(base / "encre.bmp")
        reglages = ["--turdsize", "60", "--alphamax", "1.1", "--opttolerance", "0.4"]
        subprocess.run(["potrace", base / "encre.bmp", "-s", "-o", f"{sortie}.svg", *reglages], check=True)
        subprocess.run(["potrace", base / "encre.bmp", "-b", "pgm", "-r", "72", "-o", base / "trace.pgm", *reglages], check=True)
        trace = np.asarray(Image.open(base / "trace.pgm").convert("L").resize(grand.size, Image.LANCZOS)) < 128
        zone.resize((zone.width * 2, zone.height * 2), Image.LANCZOS).save(f"{sortie}-photo.webp", quality=80)
    commun = (encre & trace).sum() / (encre | trace).sum()
    print(f"Page {page}, ligne {ligne} : photo de {zone.width} x {zone.height} pixels, recouvrement {commun:.1%} -> {sortie.name}.svg")


if __name__ == "__main__":
    main(*sys.argv[1:4])
