"""Décode le texte du PDF imprimé, signe par signe, sans lecture automatique.

Le PDF est composé avec ArabTeX : il contient le corps des lettres, les points
et les voyelles séparément, chacun avec sa position. La table des signes est
dans donnees/signes-xnsh14.csv. Un signe ou un assemblage inconnu donne ⟨?⟩.

    .venv/bin/python outils/texte_imprime.py wakana-haqqan
"""
import csv
import json
import sys
import unicodedata
from collections import Counter, defaultdict

from pdfminer.pdfdevice import PDFTextDevice
from pdfminer.pdfinterp import PDFPageInterpreter, PDFResourceManager
from pdfminer.pdfpage import PDFPage

from correspondance import RACINE, verifier_empreinte

POLICE = "xnsh14"
MILIEU_DE_PAGE = 298
INCONNU = "⟨?⟩"

# (corps, points) -> lettre. Les points : nombre et côté.
LETTRES = {
    ("alif", ""): "ا", ("hamza", ""): "ء", ("lam", ""): "ل", ("mim", ""): "م", ("kaf", ""): "ك",
    ("ra", ""): "ر", ("ra", "1 dessus"): "ز", ("dal", ""): "د", ("dal", "1 dessus"): "ذ",
    ("ha", ""): "ح", ("ha", "1 dessus"): "خ", ("ha", "1 dessous"): "ج",
    ("sin", ""): "س", ("sin", "3 dessus"): "ش", ("sad", ""): "ص", ("sad", "1 dessus"): "ض",
    ("ta", ""): "ط", ("ta", "1 dessus"): "ظ", ("ayn", ""): "ع", ("ayn", "1 dessus"): "غ",
    ("fa", "1 dessus"): "ف", ("fa", "2 dessus"): "ق", ("qaf", "2 dessus"): "ق",
    ("he", ""): "ه", ("he", "2 dessus"): "ة", ("waw", ""): "و",
    ("noun", ""): "\u06ba", ("noun", "1 dessus"): "ن",
    ("ya", ""): "ى", ("ya", "2 dessous"): "ي", ("ya couche", ""): "\u06d2",
    ("dent", "1 dessus"): "ن", ("dent", "2 dessus"): "ت", ("dent", "3 dessus"): "ث",
    ("dent", "1 dessous"): "ب", ("dent", "2 dessous"): "ي",
}
PETITES = {"waw": "\u06e5", "ya couche": "\u06e6"}
SIGNES = {"damma": "\u064f", "dammatan": "\u064c", "chadda": "\u0651", "soukoun": "\u0652",
          "alif suscrit": "\u0670", "madda": "\u0653"}
FINS = ("fin", "seul")
# Lettres qui ne s'attachent jamais à la suivante : après elles, seul l'écart dit si le mot est fini.
# Dans un mot, l'écart ne prend que quelques valeurs fixes. Entre deux mots, il varie avec la ligne.
NON_LIANTES = {"alif", "lam-alif", "ra", "dal", "waw", "hamza"}
ECARTS_DANS_UN_MOT = (-3.0, -1.5, 0.0, 1.5)
ECARTS_PROPRES = {204: 7.3, 231: 7.3, 26: 7.3, 187: 3.0}  # formes dessinées plus loin que les autres
SOUS_LA_LETTRE = -3
HAMZAS = ("\u0654", "\u0655")


def dans_un_mot(ecart, code):
    fixes = ECARTS_DANS_UN_MOT + ((ECARTS_PROPRES[code],) if code in ECARTS_PROPRES else ())
    return any(abs(ecart - f) < 0.15 for f in fixes)


class Lecteur(PDFTextDevice):
    """Garde le code, la position, la taille et la largeur de chaque signe."""

    def begin_page(self, page, ctm):
        self.signes, self.autres = [], []

    def render_char(self, matrix, font, fontsize, scaling, rise, cid, ncs, graphicstate):
        largeur = font.char_width(cid) * fontsize * scaling
        if POLICE in font.fontname:
            self.signes.append((cid, matrix[4], matrix[5], fontsize, largeur))
        else:
            self.autres.append((font.fontname.split("+")[-1], cid, matrix[4], matrix[5]))
        return largeur


def signes_des_pages(pdf, premiere, derniere):
    ressources = PDFResourceManager()
    lecteur = Lecteur(ressources)
    interprete = PDFPageInterpreter(ressources, lecteur)
    with open(pdf, "rb") as f:
        for numero, page in enumerate(PDFPage.get_pages(f), 1):
            if premiere <= numero <= derniere:
                interprete.process_page(page)
                yield numero, lecteur.signes, lecteur.autres
            elif numero > derniere:
                return


def assembler(signes, table):
    """Attache points et voyelles à leur lettre, dans l'ordre du PDF (de gauche à droite).

    Ce qui est au-dessus d'une lettre est écrit avant elle ; ce qui est dessous, après.
    Deux exceptions : la partie lam de « lam-alif », et une lettre suivie du signe vide.
    """
    lettres, attente = [], []
    for i, (code, x, y, taille, largeur) in enumerate(signes):
        role, corps, forme = table[code]
        if role == "lettre" or role == "trait":
            lettres.append(dict(code=code, corps=corps, forme=forme, role=role, x=x, y=y, taille=taille,
                                largeur=largeur, signes=attente, lam=[], ouverte=False))
            attente = []
            suite = i + 1
            while suite < len(signes) and table[signes[suite][0]][0] in ("points", "voyelle"):
                suite += 1
            lettres[-1]["ouverte"] = suite < len(signes) and table[signes[suite][0]][0] == "vide"
        elif role == "vide":
            if lettres:
                lettres[-1]["ouverte"] = False
        else:
            avant = lettres[-1] if lettres else None
            proche = avant and abs(y - avant["y"]) < 30 and -8 < x - avant["x"] < 30
            signe = (corps, round(x - avant["x"], 1) if avant else 0, round(y - avant["y"], 1) if avant else 0)
            if proche and avant["ouverte"]:
                avant["signes"].append(signe)
            elif proche and avant["corps"] == "lam-alif" and 5 < signe[1] < 10:
                avant["lam"].append(signe)
            elif proche and (signe[2] < SOUS_LA_LETTRE or signe[2] < 1 and signe[1] < 20):
                avant["signes"].append(signe)
            elif proche and i + 1 == len(signes):
                avant["signes"].append(signe)
            else:
                attente.append((corps, None, y))
    # Hauteur des signes écrits avant leur lettre : on la calcule maintenant.
    for lettre in lettres:
        lettre["signes"] = [(c, dx, dy if dx is not None else round(dy - lettre["y"], 1))
                            for c, dx, dy in lettre["signes"]]
    return lettres, attente


def voyelles(signes, inconnus):
    """La fatha et la kasra ont le même dessin : seule la place les distingue.

    Avec une chadda, la kasra est entre la chadda et la lettre, la fatha au-dessus de la chadda.
    """
    sortie = ""
    chadda = next((h for c, _, h in signes if c == "chadda"), None)
    for corps, _, hauteur in signes:
        dessous = hauteur < SOUS_LA_LETTRE or (chadda is not None and hauteur < chadda)
        if corps == "fatha ou kasra":
            sortie += "\u0650" if dessous else "\u064e"
        elif corps == "fathatan ou kasratan":
            sortie += "\u064d" if dessous else "\u064b"
        elif corps == "hamza":
            sortie = ("\u0655" if hauteur < SOUS_LA_LETTRE else "\u0654") + sortie
        elif corps in SIGNES:
            sortie += SIGNES[corps]
        else:
            inconnus.append(corps)
            sortie += INCONNU
    return sortie


POINTS = {"1 dessus", "2 dessus", "3 dessus", "1 dessous", "2 dessous"}


def fiche_lettre(texte, lettre, caractere, forme, signes):
    """Une lettre du demi-vers, avec sa position dans le mot et sa place sur la page (en points PDF)."""
    return dict(mot=texte.count(" ") + 1, lettre=caractere, forme=forme, signes=signes, code=lettre["code"],
                x=round(lettre["x"], 1), y=round(lettre["y"], 1), largeur=round(lettre["largeur"], 1))


def ecrire(lettres, inconnus):
    """Texte et lettres d'un demi-vers. L'arabe se lit de droite à gauche : on part de la fin."""
    ordre = list(reversed(lettres))
    pleines = [l for l in ordre if l["taille"] > 20]
    texte, detail, precedente = "", [], None
    for rang, lettre in enumerate(ordre):
        points = " ".join(s[0] for s in lettre["signes"] if s[0] in POINTS)
        marques = voyelles([s for s in lettre["signes"] if s[0] not in POINTS], inconnus)
        if lettre["role"] == "trait":
            # Une hamza posée sur un trait n'a pas de lettre à elle : le trait (U+0640) la porte.
            marques = ("\u0640" if marques[:1] in HAMZAS else "") + marques
            texte += marques
            if marques:
                detail[-1]["signes"] += marques
            if points:
                inconnus.append(f"points sur un trait : {points}")
            continue
        if lettre["taille"] <= 20:
            petite = PETITES.get(lettre["corps"], INCONNU)
            texte += petite
            detail[-1]["signes"] += petite
            continue
        if precedente and lettre["forme"] in ("debut", "seul") and precedente["forme"] in FINS:
            ecart = precedente["x"] - (lettre["x"] + lettre["largeur"])
            libre = precedente["corps"] in NON_LIANTES or lettre["corps"] == "hamza"
            if not (libre and dans_un_mot(ecart, lettre["code"])):
                texte += " "
        corps = lettre["corps"]
        if corps == "lam-alif":
            lam = voyelles(lettre["lam"], inconnus)
            texte += "ل" + lam + "ا" + marques
            detail += [fiche_lettre(texte, lettre, "ل", "debut" if lettre["forme"] == "seul" else "milieu", lam),
                       fiche_lettre(texte, lettre, "ا", "fin", marques)]
        elif corps == "dent" and not points and precedente and precedente["corps"] in ("sin", "sad"):
            texte += marques  # fin du trait de sin ou de sad, pas une lettre
            detail[-1]["signes"] += marques
            continue
        else:
            if corps == "dent" and not points and marques[:1] in HAMZAS:
                caractere, marques = "\u0626", marques[1:]
            else:
                caractere = LETTRES.get((corps, points))
            if caractere is None:
                inconnus.append(f"{corps} + « {points} » (code {lettre['code']})")
                caractere = INCONNU
            texte += caractere + marques
            detail.append(fiche_lettre(texte, lettre, caractere, lettre["forme"], marques))
        if precedente:
            lie = precedente["forme"] in ("debut", "milieu")
            if lie != (lettre["forme"] in ("milieu", "fin")):
                inconnus.append(f"enchaînement {precedente['code']} ({precedente['forme']}) "
                                f"puis {lettre['code']} ({lettre['forme']})")
        precedente = lettre
    return texte, detail


def rangees(lettres):
    """Les lignes de vers d'une page : celles qui ont un grand vide au milieu."""
    lignes = []
    for lettre in lettres:
        if not lignes or lettre["x"] < lignes[-1][-1]["x"] - 250:
            lignes.append([])
        lignes[-1].append(lettre)
    for ligne in lignes:
        gauche = [l for l in ligne if l["x"] < MILIEU_DE_PAGE]
        droite = [l for l in ligne if l["x"] >= MILIEU_DE_PAGE]
        if gauche and droite and droite[0]["x"] - gauche[-1]["x"] - gauche[-1]["largeur"] > 20:
            yield droite, gauche


def lire(identifiant):
    """Les demi-vers décodés et les anomalies de décodage.

    Un signe d'une autre police dans un vers (étoile, tiret) n'est pas transcrit : il doit avoir sa remarque.
    """
    dossier = RACINE / "donnees" / identifiant
    fiche = json.loads((dossier / "khassida.json").read_text())
    temoin = fiche["temoins"]["imprime"]
    pdf = RACINE / temoin["fichier"]
    verifier_empreinte(pdf, temoin["sha256"])
    table = {int(l["code"]): (l["role"], l["corps"], l["forme"])
             for l in csv.DictReader(open(RACINE / "donnees" / f"signes-{POLICE}.csv"))}
    attendues = Counter(int(l["imprime_page"]) for l in csv.DictReader(open(dossier / "correspondance.csv"))
                        if l["hemistiche"] == "1")
    remarques = {(int(l["beuyit"]), int(l["hemistiche"])): l
                 for l in csv.DictReader(open(dossier / "imprime-remarques.csv"))}
    vers, anomalies, etrangers = [], [], set()
    for page, signes, autres in signes_des_pages(pdf, min(attendues), max(attendues)):
        absents = sorted({s[0] for s in signes} - set(table))
        if absents:
            sys.exit(f"Page {page} : signes absents de la table {absents}")
        lettres, reste = assembler(signes, table)
        lignes = list(rangees(lettres))
        if len(lignes) != attendues[page] or reste:
            sys.exit(f"Page {page} : {len(lignes)} lignes de vers au lieu de {attendues[page]}, {len(reste)} signes perdus")
        for ligne in lignes:
            beuyit = len(vers) // 2 + 1
            hauteur = Counter(round(l["y"]) for moitie in ligne for l in moitie).most_common(1)[0][0]
            etrangers |= {(beuyit, 1 if x > MILIEU_DE_PAGE else 2) for _, _, x, y in autres if abs(y - hauteur) < 15}
            for demi, moitie in enumerate(ligne, 1):
                inconnus = []
                texte, detail = ecrire(moitie, inconnus)
                texte = unicodedata.normalize("NFC", texte)
                remarque = remarques.get((beuyit, demi))
                if remarque and remarque["avant"]:
                    texte = changer_espaces(texte, detail, remarque)
                vers.append((beuyit, demi, page, texte, detail))
                anomalies += [(beuyit, demi, i) for i in inconnus]
    if etrangers - set(remarques):
        sys.exit(f"Signes d'une autre police sans remarque : {sorted(etrangers - set(remarques))}")
    return vers, anomalies


def changer_espaces(texte, detail, remarque):
    """Applique une remarque sur la coupure des mots. Elle ne peut changer que des espaces, jamais une lettre."""
    avant, apres = (unicodedata.normalize("NFC", remarque[c]) for c in ("avant", "apres"))
    if avant.replace(" ", "") != apres.replace(" ", "") or texte.count(avant) != 1:
        sys.exit(f"Remarque impossible à appliquer au beuyit {remarque['beuyit']} : « {avant} » → « {apres} »")
    nouveau = texte.replace(avant, apres)
    base = [c for c in unicodedata.normalize("NFD", nouveau) if c == " " or unicodedata.category(c) == "Lo"]
    mots = [m for m, mot in enumerate("".join(base).split(), 1) for _ in mot]
    if len(mots) != len(detail):
        sys.exit(f"Beuyit {remarque['beuyit']} : {len(mots)} lettres dans le texte, {len(detail)} dans le détail")
    for lettre, mot in zip(detail, mots):
        lettre["mot"] = mot
    return nouveau


def main(identifiant):
    vers, anomalies = lire(identifiant)
    dossier = RACINE / "donnees" / identifiant
    (dossier / "imprime.txt").write_text("".join(f"{identifiant}|{b}|{d}|{t}\n" for b, d, _, t, _ in vers))
    with open(dossier / "imprime-lettres.csv", "w", newline="") as f:
        champs = ["beuyit", "hemistiche", "mot", "rang", "lettre", "forme", "signes", "imprime_page", "x", "y", "largeur", "code"]
        sortie = csv.DictWriter(f, champs, lineterminator="\n")
        sortie.writeheader()
        for b, d, page, _, detail in vers:
            for rang, lettre in enumerate(detail, 1):
                sortie.writerow(dict(lettre, beuyit=b, hemistiche=d, rang=rang, imprime_page=page))
    print(f"{len(vers)} demi-vers, {sum(len(t.split()) for *_, t, _ in vers)} mots, "
          f"{sum(len(l) for *_, l in vers)} lettres, {len(anomalies)} anomalies")
    for a in anomalies:
        print("  anomalie", *a)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wakana-haqqan")
