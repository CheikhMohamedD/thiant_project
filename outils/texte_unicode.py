"""Lit le texte d'un PDF qui a sa table Unicode, signe par signe, sans lecture automatique.

Dans ces PDF, chaque voyelle suit sa lettre et l'ordre est celui de la lecture.
Copier-coller mélange pourtant les signes : on part donc de la place de chacun.
L'écart entre deux lettres dit s'il y a un mot, un espace ou le milieu du vers.
Un écart jamais vu arrête l'outil : il ne devine pas.

    .venv/bin/python outils/texte_unicode.py tuhfatou
"""
import csv
import json
import sys
import unicodedata
from collections import Counter

from pdfminer.pdfdevice import PDFTextDevice
from pdfminer.pdfinterp import PDFPageInterpreter, PDFResourceManager
from pdfminer.pdfpage import PDFPage

from correspondance import RACINE, verifier_empreinte

# Écart avant une lettre, en points PDF.
DANS_UN_MOT, ENTRE_DEUX_MOTS, MILIEU_DU_VERS = (-0.3, 0.3), (7, 9.5), (20, 45)
ALLONGEMENT = "\u0640"  # étire le trait, ne se transcrit pas : voir docs/types-de-texte.md


class Lecteur(PDFTextDevice):
    """Garde chaque signe droit de la police du texte : sa valeur, sa place, sa largeur."""

    def __init__(self, ressources, police):
        super().__init__(ressources)
        self.police = police

    def begin_page(self, page, ctm):
        self.hauteur, self.signes = page.mediabox[3], []

    def render_char(self, matrix, font, fontsize, scaling, rise, cid, ncs, graphicstate):
        largeur = font.char_width(cid) * fontsize * scaling
        penche = abs(matrix[1]) > 1e-6  # le filigrane est écrit de travers
        if self.police in font.fontname and not penche:
            self.signes.append((font.to_unichr(cid), matrix[4], matrix[5], largeur * matrix[0], matrix[0]))
        return largeur


def lignes(signes):
    """Les lignes d'une page, de haut en bas. Une voyelle appartient à la lettre qu'elle suit."""
    rangees = {}
    base = None
    for valeur, x, y, largeur, etirement in signes:
        if unicodedata.category(valeur[0]) != "Mn":
            base = round(y, 1)
        rangees.setdefault(base, []).append((valeur, x, largeur, etirement))
    return [(y, rangees[y]) for y in sorted(rangees, reverse=True)]


def demi_vers(signes, ou):
    """Le texte des deux moitiés d'une ligne."""
    moities, precedente = [""], None
    for valeur, x, largeur, etirement in signes:
        if unicodedata.category(valeur[0]) != "Mn":
            if precedente is not None:
                ecart = (precedente - x - largeur) / etirement
                if ENTRE_DEUX_MOTS[0] < ecart < ENTRE_DEUX_MOTS[1]:
                    moities[-1] += " "
                elif MILIEU_DU_VERS[0] < ecart < MILIEU_DU_VERS[1]:
                    moities.append("")
                elif not DANS_UN_MOT[0] < ecart < DANS_UN_MOT[1]:
                    sys.exit(f"{ou} : écart inconnu de {ecart:.1f} avant « {valeur} »")
            precedente = x
        if valeur != ALLONGEMENT:
            moities[-1] += valeur
    if len(moities) != 2:
        sys.exit(f"{ou} : {len(moities)} moitiés au lieu de 2")
    return [unicodedata.normalize("NFC", m) for m in moities]


def lire(identifiant):
    """[(beuyit, demi-vers, texte)], aux pages et aux lignes que donne correspondance.csv."""
    dossier = RACINE / "donnees" / identifiant
    temoin = json.loads((dossier / "khassida.json").read_text())["temoins"]["imprime"]
    pdf = RACINE / temoin["fichier"]
    verifier_empreinte(pdf, temoin["sha256"])
    attendues = Counter(int(l["imprime_page"]) for l in csv.DictReader(open(dossier / "correspondance.csv"))
                        if l["hemistiche"] == "1")
    bas, haut = (1 - z for z in reversed(temoin["zone"]))
    ressources = PDFResourceManager()
    lecteur = Lecteur(ressources, temoin["police"])
    interprete = PDFPageInterpreter(ressources, lecteur)
    vers = []
    with open(pdf, "rb") as f:
        for numero, page in enumerate(PDFPage.get_pages(f), 1):
            if numero not in attendues:
                continue
            interprete.process_page(page)
            premier, dernier = temoin["premier_vers"], temoin["dernier_vers"]
            haut_page = 1 - premier["y_min"] if numero == premier["page"] else haut
            bas_page = 1 - dernier["y_max"] if numero == dernier["page"] else bas
            trouvees = [(y, s) for y, s in lignes(lecteur.signes)
                        if bas_page * lecteur.hauteur < y < haut_page * lecteur.hauteur]
            if len(trouvees) != attendues[numero]:
                sys.exit(f"Page {numero} : {len(trouvees)} lignes de texte, {attendues[numero]} comptées sur l'image")
            for _, signes in trouvees:
                beuyit = len(vers) // 2 + 1
                vers += [(beuyit, i, t) for i, t in enumerate(demi_vers(signes, f"beuyit {beuyit}"), 1)]
    return vers


def main(identifiant):
    vers = lire(identifiant)
    (RACINE / "donnees" / identifiant / "imprime.txt").write_text(
        "".join(f"{identifiant}|{b}|{d}|{t}\n" for b, d, t in vers))
    lettres = sum(unicodedata.category(c) == "Lo" for *_, t in vers for c in unicodedata.normalize("NFD", t))
    print(f"{identifiant} : {len(vers)} demi-vers, {sum(len(t.split()) for *_, t in vers)} mots, {lettres} lettres")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
