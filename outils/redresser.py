"""Remet à plat les photos d'un livret, d'après le filet noir qui encadre chaque page.

La fiche donne les quatre coins à peu près. L'outil suit ensuite le filet, qui
est courbe quand la page l'est, et étire l'image pour le rendre droit.
Il ne touche pas à l'écriture : aucun nettoyage, aucune retouche.

    .venv/bin/python outils/redresser.py tuhfatou
"""
import json
import sys

import numpy as np
from PIL import Image

from correspondance import RACINE, verifier_empreinte

LARGEUR, HAUTEUR = 1000, 1560
MARGES = (34, 55)  # distance maximale entre le segment droit et le filet, en pixels : page plate, page courbe
POINTS = 120       # points suivis le long de chaque bord


def lire(image, x, y):
    """Couleur de l'image en des points quelconques, entre les pixels si besoin."""
    h, l = image.shape[:2]
    x, y = np.clip(x, 0, l - 1.001), np.clip(y, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = (x - x0), (y - y0)
    if image.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    haut = image[y0, x0] * (1 - fx) + image[y0, x0 + 1] * fx
    bas = image[y0 + 1, x0] * (1 - fx) + image[y0 + 1, x0 + 1] * fx
    return haut * (1 - fy) + bas * fy


def suivre(rouge, a, b):
    """La courbe du filet. La marge large ne sert que si l'étroite échoue : elle atteint parfois le filet d'à côté."""
    for marge in MARGES:
        courbe, part, ecart = essayer(rouge, a, b, marge)
        if part >= 0.95:
            return courbe, ecart
    sys.exit("Filet introuvable : vérifier le « cadre » de cette page dans la fiche")


def essayer(rouge, a, b, marge):
    """Suit le filet noir de a vers b : la courbe, la part des points qui sont dessus, leur écart en pixels."""
    a, b = np.array(a, float), np.array(b, float)
    sens = (b - a) / np.linalg.norm(b - a)
    normale = np.array([-sens[1], sens[0]])
    t = np.linspace(0.02, 0.98, POINTS)
    ecarts = np.arange(-marge, marge + 1)
    fil = np.zeros((POINTS, len(ecarts)))
    for glisse in range(-4, 5, 2):  # moyenne le long du bord : un filet est continu, une lettre non
        points = a + t[:, None, None] * (b - a) + ecarts[None, :, None] * normale + glisse * sens
        fil += lire(rouge, points[..., 0], points[..., 1]) / 5
    # Un filet est plus sombre que ce qui l'entoure, des deux côtés.
    creux = np.minimum(np.roll(fil, 5, 1), np.roll(fil, -5, 1)) - fil
    creux[:, :5] = creux[:, -5:] = -50
    # Chemin le plus sombre, qui ne saute pas de plus de deux pixels d'un point au suivant.
    total, venue = creux[0].copy(), np.zeros(creux.shape, int)
    for i in range(1, POINTS):
        choix = np.stack([np.roll(total, s) - 4 * abs(s) for s in (-2, -1, 0, 1, 2)])
        venue[i] = np.argmax(choix, 0)
        total = choix.max(0) + creux[i]
    place = int(np.argmax(total))
    chemin = [place]
    for i in range(POINTS - 1, 0, -1):
        place = (place - (venue[i][place] - 2)) % len(ecarts)
        chemin.append(place)
    trouve = ecarts[np.array(chemin[::-1])]
    courbe = np.polynomial.Polynomial.fit(t, trouve, 5, domain=[0, 1])
    garde = np.abs(courbe(t) - trouve) < 4
    if garde.mean() < 0.5:
        return None, 0, 99
    courbe = np.polynomial.Polynomial.fit(t[garde], trouve[garde], 5, domain=[0, 1])
    reste = np.abs(courbe(t) - trouve)
    return (lambda s: a + s[:, None] * (b - a) + courbe(s)[:, None] * normale), (reste < 4).mean(), float(np.median(reste))


def croisement(un, deux):
    """Les deux places où deux courbes se coupent, chacune le long de la sienne."""
    s = np.linspace(-0.05, 1.05, 2200)
    p, q = un(s), deux(s)
    distances = ((p[::4, None] - q[None, ::4]) ** 2).sum(-1)
    i, j = np.unravel_index(np.argmin(distances), distances.shape)
    return s[4 * i], s[4 * j]


def redresser(photo, cadre, bande=(0, 1), echelle=1):
    """L'intérieur du cadre, à plat. Les quatre bords suivis deviennent les quatre bords de l'image.

    Pour agrandir une ligne : « bande » dit sa hauteur, en part de la page, et « echelle » de combien.
    """
    image = np.asarray(photo.convert("RGB"), float)
    hg, hd, bd, bg = cadre
    rouge = image[..., 0]  # l'encre rouge disparaît dans ce canal : il ne reste que le noir
    (haut, e1), (droite, e2), (bas, e3), (gauche, e4) = (
        suivre(rouge, hg, hd), suivre(rouge, hd, bd), suivre(rouge, bg, bd), suivre(rouge, hg, bg))
    h0, g0 = croisement(haut, gauche)
    h1, d0 = croisement(haut, droite)
    b0, g1 = croisement(bas, gauche)
    b1, d1 = croisement(bas, droite)
    u = np.linspace(0, 1, LARGEUR * echelle)
    v = np.linspace(*bande, round(HAUTEUR * echelle * (bande[1] - bande[0])))
    H, B = haut(h0 + u * (h1 - h0)), bas(b0 + u * (b1 - b0))
    G, D = gauche(g0 + v * (g1 - g0)), droite(d0 + v * (d1 - d0))
    U, V = u[None, :, None], v[:, None, None]
    coins = ((1 - U) * (1 - V) * H[0] + U * (1 - V) * H[-1] + (1 - U) * V * B[0] + U * V * B[-1])
    place = (1 - V) * H[None] + V * B[None] + (1 - U) * G[:, None] + U * D[:, None] - coins
    plat = lire(image, place[..., 0], place[..., 1])
    return Image.fromarray(plat.round().astype("uint8")), max(e1, e2, e3, e4)


def pages_redressees(temoin, dossier):
    """{page: image à plat}. Une page déjà faite est gardée."""
    dossier.mkdir(parents=True, exist_ok=True)
    pages = {}
    for photo in temoin["photos"]:
        source = RACINE / temoin["dossier"] / photo["fichier"]
        verifier_empreinte(source, photo["sha256"])
        sortie = dossier / f"{photo['page']:02d}.png"
        if not sortie.exists():
            image, ecart = redresser(Image.open(source), photo["cadre"])
            image.save(sortie)
            print(f"  page {photo['page']} à plat, filet suivi à {ecart:.1f} pixel près")
        pages[photo["page"]] = sortie
    return pages


if __name__ == "__main__":
    identifiant = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
    fiche = json.loads((RACINE / "donnees" / identifiant / "khassida.json").read_text())
    pages_redressees(fiche["temoins"]["calligraphie"], RACINE / ".pages" / identifiant / "calligraphie")
