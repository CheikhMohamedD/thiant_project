"""Sépare l'encre noire de l'encre rouge, isole chaque morceau et en suit le contour.

Dans le livret, une lettre noire porte des signes rouges, et une lettre rouge des signes noirs.
La couleur sépare donc déjà les lettres de leurs signes. Rien n'est redessiné : le contour suit l'encre.
"""
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from PIL import Image, ImageFilter

NOIR, ROUGE = "noir", "rouge"
GRAIN = 200  # une tache ou un trou plus petit vient du papier : environ 3 pixels de côté sur la photo
SEUIL_ENCRE = 0.68  # part de la clarté du papier, dans le canal vert : à mi-chemin entre l'encre et le papier
ECART_ROUGE = 0.13  # mesuré sur le livret : 0,03 au plus entre rouge et vert pour le noir, 0,28 au moins pour le rouge


def papier(canal, pas=160):
    """La clarté du papier autour de chaque point : l'ombre d'une photo n'est pas de l'encre."""
    h, l = canal.shape
    petites = np.array([[np.percentile(canal[y : y + 2 * pas, x : x + 2 * pas], 90) for x in range(0, l, pas)] for y in range(0, h, pas)], "float32")
    return np.asarray(Image.fromarray(petites).resize((l, h), Image.BICUBIC))


def flou(masque, rayon):
    return np.asarray(Image.fromarray((masque * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(rayon)), float)


def separer(image):
    """{couleur: masque}. L'encre rouge est claire dans le canal rouge et sombre dans le vert."""
    lisse = np.asarray(image.filter(ImageFilter.GaussianBlur(1.6)), "float32")
    r, v = (lisse[..., c] / papier(lisse[..., c]) for c in (0, 1))
    encre = v < SEUIL_ENCRE
    # La couleur se décide avec les voisins : le bord d'un trait rouge est trop pâle pour en juger seul.
    rouge = encre & (flou(encre & (r - v > ECART_ROUGE), 5) > flou(encre, 5) / 2)
    return {NOIR: encre & ~rouge, ROUGE: rouge}


def etiqueter(masque):
    """Un numéro par morceau d'encre d'un seul tenant."""
    etiquettes, parent, precedents = np.zeros(masque.shape, int), [0], []

    def racine(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for y, rangee in enumerate(masque):
        bords = np.diff(np.concatenate(([0], rangee.astype(int), [0])))
        actuels = []
        for debut, fin in zip(np.flatnonzero(bords == 1), np.flatnonzero(bords == -1)):
            voisins = {racine(n) for a, b, n in precedents if a < fin and b > debut}
            numero = min(voisins) if voisins else len(parent)
            if not voisins:
                parent.append(numero)
            for n in voisins:
                parent[n] = numero
            etiquettes[y, debut:fin] = numero
            actuels.append((debut, fin, numero))
        precedents = actuels
    return np.array([racine(i) for i in range(len(parent))])[etiquettes]


def tracer(masque, sortie, *options):
    """Lance potrace sur un masque et écrit son résultat."""
    with tempfile.TemporaryDirectory() as temporaire:
        entree = Path(temporaire) / "m.bmp"
        Image.fromarray(np.where(masque, 0, 255).astype("uint8")).save(entree)
        subprocess.run(["potrace", entree, "-o", sortie, "--turdsize", str(GRAIN), "--alphamax", "1.1", "--opttolerance", "0.4", *options], check=True)


def contour(masque, stylo):
    """Suit le bord du masque et le dessine au stylo, en pixels du masque, y vers le bas."""
    ys, xs = np.nonzero(masque)
    x0, y0 = max(xs.min() - 4, 0), max(ys.min() - 4, 0)
    morceau = masque[y0 : ys.max() + 5, x0 : xs.max() + 5]
    with tempfile.TemporaryDirectory() as temporaire:
        sortie = Path(temporaire) / "m.svg"
        tracer(morceau, sortie, "-s")
        svg = sortie.read_text()
    for trace in re.findall(r'<path d="([^"]+)"', svg):  # potrace compte en dixièmes de pixel, y vers le haut
        parse_path(trace, TransformPen(stylo, (0.1, 0, 0, -0.1, int(x0), int(y0) + morceau.shape[0])))


def fidelite(masque):
    """Part commune entre l'encre et l'intérieur des contours."""
    with tempfile.TemporaryDirectory() as temporaire:
        sortie = Path(temporaire) / "m.pgm"
        tracer(masque, sortie, "-b", "pgm", "-r", "72")
        rempli = np.asarray(Image.open(sortie).convert("L").resize(masque.shape[::-1], Image.LANCZOS)) < 128
    return (masque & rempli).sum() / (masque | rempli).sum()
