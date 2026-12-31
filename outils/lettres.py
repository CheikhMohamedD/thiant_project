"""Découpe les mots qui illustrent docs/lettres.md, dans les deux PDF.

Un mot se désigne par son beuyit, son demi-vers et sa place dans la vignette
de site/vignettes, en millièmes de la largeur.

    .venv/bin/python outils/lettres.py
"""
from PIL import Image

from correspondance import RACINE

VIGNETTES = RACINE / "site" / "vignettes" / "wakana-haqqan"
IMAGES = RACINE / "site" / "images"
HAUTEUR = 120

# nom : (beuyit-demi-vers, calligraphie, imprimé)
MOTS = {
    "fa": ("113-1", (675, 980), (690, 940)),
    "fa-milieu": ("048-1", (745, 980), (720, 935)),
    "qaf": ("008-1", (690, 975), (685, 940)),
    "qaf-milieu": ("048-1", (275, 512), (295, 500)),
    "qaf-fin": ("142-2", (452, 615), (445, 600)),
    "dal": ("008-1", (497, 687), (505, 680)),
    "dhal": ("003-1", (725, 975), (690, 935)),
    "ta": ("063-1", (22, 282), (75, 330)),
    "kaf": ("048-1", (610, 752), (622, 727)),
    "ya-fin": ("138-1", (708, 975), (628, 935)),
    "damma": ("113-1", (420, 682), (440, 680)),
    "soukoun": ("008-1", (10, 268), (75, 272)),
    "variante-006": ("006-1", (325, 672), (345, 590)),
    "fin-de-ligne": ("092-2", (15, 230), (75, 275)),
}


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    for nom, (vers, calligraphie, imprime) in MOTS.items():
        for suffixe, (a, b) in (("c", calligraphie), ("i", imprime)):
            image = Image.open(VIGNETTES / f"{vers}-{suffixe}.webp").convert("L")
            mot = image.crop((a * image.width // 1000, 0, b * image.width // 1000, image.height))
            mot.resize((round(mot.width * HAUTEUR / mot.height), HAUTEUR), Image.LANCZOS).save(
                IMAGES / f"{nom}-{suffixe}.png", optimize=True)
    print(f"{len(MOTS)} mots découpés")


if __name__ == "__main__":
    main()
