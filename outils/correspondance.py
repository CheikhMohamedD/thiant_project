"""Relie chaque demi-vers de la calligraphie au même demi-vers de l'imprimé.

Aucun texte n'est lu : l'outil compte les lignes des deux PDF et s'arrête si
les nombres ne tombent pas juste.

    .venv/bin/python outils/correspondance.py wakana-haqqan
"""
import csv
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

RACINE = Path(__file__).resolve().parent.parent
DPI = 200


def verifier_empreinte(chemin, attendue):
    if not chemin.exists():
        sys.exit(f"PDF absent : {chemin.relative_to(RACINE)} (voir docs/licence.md)")
    if hashlib.sha256(chemin.read_bytes()).hexdigest() != attendue:
        sys.exit(f"Empreinte différente : {chemin.name} n'est pas le PDF attendu")


def fichiers_du_temoin(temoin):
    """(fichier, empreinte) : un seul PDF, ou une photo par page."""
    if "photos" in temoin:
        return [(f"{temoin['dossier']}/{p['fichier']}", p["sha256"]) for p in temoin["photos"]]
    return [(temoin["fichier"], temoin["sha256"])]


def empreinte_du_temoin(temoin):
    """Une seule empreinte par témoin. Pour des photos : celle de la liste de leurs empreintes, dans l'ordre des pages."""
    if "photos" in temoin:
        return hashlib.sha256("\n".join(p["sha256"] for p in temoin["photos"]).encode()).hexdigest()
    return temoin["sha256"]


def pages_en_images(pdf, dossier, premiere, derniere):
    """Convertit les pages utiles, quatre à la fois. Une page déjà faite est gardée."""
    dossier.mkdir(parents=True, exist_ok=True)

    def convertir(page):
        image = dossier / f"{page:02d}.png"
        if not image.exists():
            provisoire = dossier / f"en-cours-{page:02d}"
            subprocess.run(
                ["pdftoppm", "-r", str(DPI), "-gray", "-png", "-singlefile",
                 "-f", str(page), "-l", str(page), str(pdf), str(provisoire)],
                check=True,
            )
            provisoire.with_suffix(".png").rename(image)
        return page, image

    with ThreadPoolExecutor(4) as file:
        return dict(file.map(convertir, range(premiere, derniere + 1)))


def lignes(image, seuil, colonnes, lissage, pas):
    """Hauteur de chaque ligne d'écriture, en pixels, de haut en bas."""
    encre = np.asarray(image) < seuil
    h, l = encre.shape
    total = sum(encre[:, int(a * l) : int(b * l)].sum(1).astype(float) for a, b in colonnes)
    n = int(h * lissage)
    courbe = np.convolve(total, np.ones(n) / n, "same")
    minimum = 0.25 * np.percentile(courbe, 97)
    pas = int(h * pas)
    trouvees = []
    for y in range(int(0.03 * h), int(0.98 * h)):
        fenetre = courbe[max(0, y - pas // 2) : y + pas // 2 + 1]
        if courbe[y] == fenetre.max() and courbe[y] > minimum:
            if not trouvees or y - trouvees[-1] > 0.6 * pas:
                trouvees.append(y)
    return trouvees


REGLAGES = {
    "calligraphie": dict(seuil=90, colonnes=[(0.05, 0.95)], lissage=0.02, pas=0.06),
    "imprime": dict(seuil=128, colonnes=[(0.08, 0.46), (0.54, 0.92)], lissage=0.012, pas=0.035),
    "livret": dict(seuil=120, colonnes=[(0.03, 0.97)], lissage=0.03, pas=0.08),
}
# Ce que montre chaque image, autour de la ligne : au-dessus et au-dessous, en part de la hauteur de la page.
AUTOUR = {"calligraphie": (0.066, 0.05), "imprime": (0.034, 0.024), "livret": (0.08, 0.056)}


def vers(temoin, nom, dossier):
    """(page, ligne, y, image) de chaque ligne de vers du témoin, dans l'ordre."""
    debut, fin = temoin["premier_vers"], temoin["dernier_vers"]
    if "photos" in temoin:
        from redresser import pages_redressees  # qui se sert lui-même de ce fichier
        pages = pages_redressees(temoin, dossier)
    else:
        pages = pages_en_images(RACINE / temoin["fichier"], dossier, debut["page"], fin["page"])
    haut, bas = temoin.get("zone", (0, 1))  # sans le titre courant ni le pied de page
    sortie = []
    for numero in range(debut["page"], fin["page"] + 1):
        image = Image.open(pages[numero])
        gris = image.getchannel("G") if image.mode == "RGB" else image  # dans le vert, l'encre rouge est aussi sombre que la noire
        ys = [y for y in lignes(gris, **REGLAGES[nom]) if haut * image.height < y < bas * image.height]
        premiere = 1
        if numero == debut["page"]:
            ys = [y for y in ys if y > debut["y_min"] * image.height]
            premiere = debut["ligne"]
        if numero == fin["page"]:
            ys = [y for y in ys if y < fin["y_max"] * image.height]
        sortie += [(numero, premiere + i, y, image) for i, y in enumerate(ys)]
    derniere = sortie[-1][:2]
    if derniere != (fin["page"], fin["ligne"]):
        sys.exit(f"{nom} : dernier vers trouvé en {derniere}, attendu {fin['page']}, {fin['ligne']}")
    return sortie


def decouper(image, y, nom, gauche, droite, chemin, largeur):
    haut, bas = AUTOUR[nom]
    h, l = image.height, image.width
    zone = image.crop((int(gauche * l), max(0, int(y - haut * h)), int(droite * l), min(h, int(y + bas * h))))
    zone.resize((largeur, round(zone.height * largeur / zone.width)), Image.LANCZOS).save(chemin, quality=70)


def main(identifiant):
    dossier = RACINE / "donnees" / identifiant
    khassida = json.loads((dossier / "khassida.json").read_text())
    temoins = khassida["temoins"]
    for temoin in temoins.values():
        for fichier, empreinte in fichiers_du_temoin(temoin):
            verifier_empreinte(RACINE / fichier, empreinte)

    pages = RACINE / ".pages" / identifiant
    main_ecrite = "livret" if "photos" in temoins["calligraphie"] else "calligraphie"
    calligraphie = vers(temoins["calligraphie"], main_ecrite, pages / "calligraphie")
    imprime = vers(temoins["imprime"], "imprime", pages / "imprime")
    attendus = khassida["beuyits"]
    if len(calligraphie) != 2 * attendus or len(imprime) != attendus:
        sys.exit(
            f"Compte faux : {len(calligraphie)} demi-vers calligraphiés et "
            f"{len(imprime)} lignes imprimées pour {attendus} beuyits"
        )

    vignettes = RACINE / "site" / "vignettes" / identifiant
    vignettes.mkdir(parents=True, exist_ok=True)
    with open(dossier / "correspondance.csv", "w", newline="") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(["beuyit", "hemistiche", "calligraphie_page", "calligraphie_ligne",
                        "imprime_page", "imprime_ligne", "imprime_cote"])
        for i, (page, ligne, y, image) in enumerate(calligraphie):
            beuyit, hemistiche = i // 2 + 1, i % 2 + 1
            i_page, i_ligne, i_y, i_image = imprime[beuyit - 1]
            table.writerow([beuyit, hemistiche, page, ligne, i_page, i_ligne,
                            "droite" if hemistiche == 1 else "gauche"])
            nom = f"{beuyit:03d}-{hemistiche}"
            decouper(image, y, main_ecrite, 0.0, 1.0, vignettes / f"{nom}-c.webp", 760)
            gauche, droite = (0.5, 0.95) if hemistiche == 1 else (0.05, 0.5)
            decouper(i_image, i_y, "imprime", gauche, droite, vignettes / f"{nom}-i.webp", 560)
    print(f"{identifiant} : {attendus} beuyits, {len(calligraphie)} demi-vers reliés")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wakana-haqqan")
