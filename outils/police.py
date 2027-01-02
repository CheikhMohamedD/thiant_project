"""Fabrique une police avec les lettres séparées de tous les beuyits découpés, pour retaper le texte au clavier.

Une lettre attache la suivante à l'endroit exact où elle a été coupée. Les signes gardent leur
couleur opposée à celle de la lettre. Une forme jamais vue s'affiche comme une case vide :
la police ne remplace rien.

    .venv/bin/python outils/police.py tuhfatou

Le résultat reste sur l'ordinateur : c'est une copie du livret. Voir docs/licence.md
"""
import csv
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from itertools import combinations, groupby
from pathlib import Path

import numpy as np
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image

from correspondance import RACINE
from decouper import cadrer, encre_oubliee, familles, lire, ressemblance
from encre import contour, fidelite
from formes import LETTRE
from verifier import lire_texte

UNITES = 2        # unités de police par pixel agrandi
APPROCHE = 19     # blanc de chaque côté d'une lettre qui n'attache pas, mesuré sur la ligne
ESPACE = 26       # blanc ajouté entre deux mots : le livret les serre beaucoup
SUFFIXE = {"seul": "isol", "debut": "init", "milieu": "medi", "fin": "fina"}
FORMES = {s: f for f, s in SUFFIXE.items()}
TEINTES = ["#c83c3c", "#2878c8", "#289650", "#be7814", "#8246b4", "#1496a0"]
SOUS = {"kasra", "kasra-penchee", "tanwin-kasra"}  # les signes placés sous la lettre
SIGNES = {"fatha": 0x064E, "damma": 0x064F, "kasra": 0x0650, "chadda": 0x0651, "soukoun": 0x0652,
          "madda": 0x0653, "alif-suscrit": 0x0670, "tanwin-kasra": 0x064D, "petit-mim": 0x06E2}
AVANCES = {"petit-ya": 0x06E6, "petit-waw": 0x06E5}  # les petites lettres posées après la fin d'un pronom
AUTRES = {"soukoun-queue": "soukoun", "kasra-penchee": "kasra"}  # un second dessin du même signe, sous certaines lettres
# Les dessins qu'on choisit : ss01 allonge les queues, ss02 donne les autres formes de fin vues dans le livret.
CHOIX = {"longue": "ss01", "plate": "ss02", "courte": "ss02"}
# Les dessins que la lettre suivante impose : la liaison monte vers un ha, la queue d'un ya passe dessous.
DEVANT = {"devant-ha": [(c, "milieu") for c in "حجخ"], "devant-ya": [("ي", "fin")]}
# Une lettre jamais vue sous une forme, mais dont le corps et les points ont été vus séparément.
POINTS = {"ب": ("un", "bas"), "ج": ("un", "bas"), "ف": ("un", "bas"), "ن": ("un", "haut"), "خ": ("un", "haut"), "ذ": ("un", "haut"), "ز": ("un", "haut"),
          "ض": ("un", "haut"), "ظ": ("un", "haut"), "غ": ("un", "haut"), "ق": ("un", "haut"), "ت": ("deux", "haut"), "ي": ("deux", "bas")}
MODELES = {"un": "نب", "deux": "تي"}
CORPS = [("بتني", ("debut", "milieu")), ("بت", ("fin", "seul")), ("جحخ", tuple(SUFFIXE)), ("دذ", ("fin", "seul")), ("رز", ("fin", "seul")),
         ("صض", tuple(SUFFIXE)), ("طظ", tuple(SUFFIXE)), ("عغ", tuple(SUFFIXE)), ("فق", ("debut", "milieu"))]
ECART_POINT = {"haut": 31, "bas": 21}  # mesuré sur le noun, le dhal et le ba du premier beuyit


def etendue(masque):
    ys, xs = np.nonzero(masque)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def glyphe_signe(signe):
    return signe.replace("-", "")


def nom(lettre, forme, variante=""):
    return f"uni{ord(lettre):04X}.{SUFFIXE[forme]}" + (f".{variante.replace('-', '')}" if variante else "")


class Lettre:
    """Un dessin, son origine et ses points d'attache, en pixels agrandis."""

    def __init__(self, l):
        self.masque, self.base = l["masque"], l["base"]
        self.droite, self.gauche = l["droite"], l["gauche"]
        x0, y0, x1, y1 = etendue(self.masque)
        # Une queue qui passe sous la ligne n'écarte pas la lettre voisine.
        corps = np.flatnonzero(self.masque[: self.base].any(0))
        self.origine = self.gauche[0] if self.gauche else corps[0] - APPROCHE
        self.fin = self.droite[0] if self.droite else corps[-1] + 1 + APPROCHE
        self.haut = ((x0 + x1) / 2, y0 - 24)
        self.bas = ((corps[0] + corps[-1]) / 2, max(y1, self.base) + 24)
        self.source = l

    def accrocher(self, signes):
        """Les signes vus sur cette lettre disent où les poser."""
        for s in signes:
            x0, y0, x1, y1 = etendue(s["masque"])
            if s["signe"] in SOUS:
                self.bas = ((x0 + x1) / 2, y0)
            elif s["signe"] in SIGNES or s["signe"] in AUTRES:
                self.haut = ((x0 + x1) / 2, y1)
                return

    def unites(self, point):
        return round((point[0] - self.origine) * UNITES), round((self.base - point[1]) * UNITES)


def dessiner(masque, origine, base):
    stylo = TTGlyphPen(None)
    contour(masque, TransformPen(Cu2QuPen(stylo, 0.8), (UNITES, 0, 0, -UNITES, -origine * UNITES, base * UNITES)))
    return stylo.glyph()


def poser(fond, dessin, x, y):
    """Le fond, avec un second dessin dont le coin haut gauche est en x, y."""
    sortie = fond.copy()
    h, l = dessin.shape
    sortie[y : y + h, x : x + l] |= dessin
    return sortie


def plus_courant(groupe, combien=12):
    """Le dessin qui ressemble le plus aux autres. Au-delà de douze, on en compare douze, pris régulièrement."""
    if len(groupe) > combien:
        groupe = [groupe[int(i)] for i in np.linspace(0, len(groupe) - 1, combien)]
    cadres = [cadrer(e["masque"]) for e in groupe]
    notes = [sum(ressemblance(a, b) for b in cadres) for a in cadres] if len(groupe) > 2 else [1] * len(groupe)
    return groupe[int(np.argmax(notes))]


class Police:
    def __init__(self, lettres):
        self.glyphes, self.chasses, self.couches = {}, {}, {}
        self.lettres, self.origines = {}, {}  # nom du glyphe -> dessin, et d'où il vient
        self.attaches = []                    # signe posé sur un signe
        self.groupes = familles(lettres)
        # Parmi les répétitions d'une lettre, celle qui ressemble le plus aux autres, sauf choix noté dans la découpe.
        self.choisies = {cle: next((l for l in groupe if l.get("defaut")), None) or plus_courant(groupe) for cle, groupe in self.groupes.items()}
        self.poser_signes(lettres)
        self.poser_lettres()
        self.poser_composees()

    def ajouter(self, glyphe, lettre, origine):
        self.lettres[glyphe], self.origines[glyphe] = lettre, origine
        self.glyphes[glyphe] = dessiner(lettre.masque, lettre.origine, lettre.base)
        self.chasses[glyphe] = round((lettre.fin - lettre.origine) * UNITES)

    def poser_signes(self, lettres):
        vus = defaultdict(list)
        for l in lettres:
            for rang, s in enumerate(l["signes"]):
                vus[s["signe"]].append(s | {"lettre": l})
                if rang and s["signe"] in SIGNES and l["signes"][rang - 1]["signe"] in SIGNES:
                    self.attaches.append((l["signes"][rang - 1], s))
        self.signes = {n: plus_courant(g) for n, g in vus.items()}
        self.signes_vus = {n: len(g) for n, g in vus.items()}
        self.porteurs = {n: Counter(nom(*(s["lettre"].get(c, "") for c in ("lettre", "forme", "variante"))) for s in g) for n, g in vus.items()}
        self.marques = sorted(self.signes.keys() & (SIGNES.keys() | AUTRES.keys()))
        for n in self.marques:
            x0, y0, x1, y1 = etendue(self.signes[n]["masque"])
            self.colorer_signe(glyphe_signe(n), dessiner(self.signes[n]["masque"], (x0 + x1) / 2, y0 if n in SOUS else y1), 0)
        for n in AVANCES.keys() & self.signes.keys():  # la petite lettre se pose là où elle est, après la fin du pronom
            s = self.signes[n]
            fin = Lettre(s["lettre"]).origine
            debut = min(etendue(s["masque"])[0], fin)
            self.colorer_signe(f"uni{AVANCES[n]:04X}", dessiner(s["masque"], debut, s["lettre"]["base"]), round((fin - debut) * UNITES))

    def colorer_signe(self, glyphe, dessin, chasse):
        """Un dessin entier dans l'autre couleur que les lettres."""
        self.glyphes[f"{glyphe}.trait"] = self.glyphes[glyphe] = dessin
        self.chasses[f"{glyphe}.trait"] = self.chasses[glyphe] = chasse
        self.couches[glyphe] = [(f"{glyphe}.trait", 0)]

    def poser_lettres(self):
        for (lettre, forme, variante), groupe in self.groupes.items():
            choix = self.choisies[lettre, forme, variante]
            dessin = Lettre(choix)
            if lettre != "آ":
                for autre in [*groupe, choix]:  # le choix en dernier : sa propre place l'emporte
                    repere = Lettre(autre)
                    repere.accrocher(autre["signes"])
                    decale = dessin.origine - repere.origine, dessin.base - repere.base
                    vus = {s["signe"] in SOUS for s in autre["signes"] if s["signe"] in SIGNES or s["signe"] in AUTRES}
                    if False in vus:
                        dessin.haut = repere.haut[0] + decale[0], repere.haut[1] + decale[1]
                    if True in vus:
                        dessin.bas = repere.bas[0] + decale[0], repere.bas[1] + decale[1]
            glyphe = nom(lettre, forme, variante)
            self.ajouter(glyphe, dessin, {"de": "livret", "vus": len(groupe)})
            soudes = [s["masque"] for s in choix["signes"] if s["signe"] == "hamza" or lettre == "آ"]
            if soudes:
                self.colorer(glyphe, dessin, np.any(soudes, 0))
            if lettre == "ء":  # le livret la dessine comme un signe, dans l'autre couleur
                self.colorer_signe(glyphe, self.glyphes[glyphe], self.chasses[glyphe])
        for l in self.groupes.get(("ا", "seul", ""), []):  # l'alif de liaison porte un point de l'autre couleur
            for s in l["signes"]:
                if s["signe"] == "point-de-liaison":
                    dessin = Lettre(l)
                    dessin.haut = dessin.haut[0], etendue(s["masque"])[1] - 24
                    self.ajouter("uni0671.isol", dessin, {"de": "livret", "vus": 1})
                    self.colorer("uni0671.isol", dessin, s["masque"])

    def colorer(self, glyphe, dessin, masque):
        """Un signe soudé à sa lettre garde quand même sa couleur."""
        corps, signe = f"{glyphe}.corps", f"{glyphe}.signe"
        self.glyphes[corps] = self.glyphes[glyphe]
        self.glyphes[signe] = dessiner(masque, dessin.origine, dessin.base)
        self.glyphes[glyphe] = dessiner(masque | dessin.masque, dessin.origine, dessin.base)
        self.chasses[corps] = self.chasses[signe] = self.chasses[glyphe]
        self.couches[glyphe] = [(corps, 0xFFFF), (signe, 0)]

    def poser_composees(self):
        points = {}  # le point ou les deux points d'une lettre vue, sans son corps
        for combien, modeles in MODELES.items():
            if vue := next((self.choisies[m, "debut", ""] for m in modeles if (m, "debut", "") in self.choisies), None):
                points[combien] = cadrer(vue["masque"] & ~vue["nu"])
        for famille, formes in CORPS:
            for lettre in famille:
                for forme in formes:
                    for variante in ("", *DEVANT):
                        glyphe = nom(lettre, forme, variante)
                        modele, place = POINTS.get(lettre, ("", ""))
                        if variante == "devant-ya" and place == "bas":
                            continue  # la queue du ya occupe déjà cette place
                        freres = [c for c in famille if (c, forme, variante) in self.choisies]
                        if glyphe in self.lettres or not freres or (modele and modele not in points):
                            continue
                        self.composer(glyphe, self.choisies[freres[-1], forme, variante], points.get(modele), place)

    def composer(self, glyphe, source, point, place):
        blanc = 200  # de la place au-dessus et au-dessous pour les points
        masque = np.pad(source["nu"], ((blanc, blanc), (0, 0)))
        baisses = {c: (source[c][0], source[c][1] + blanc) if source[c] else None for c in ("droite", "gauche")}
        nu = Lettre(source | baisses | {"masque": masque, "base": source["base"] + blanc})
        colonne = masque[: nu.base - 90].any(0) if masque[: nu.base - 90].any() else masque.any(0)
        centre = int(np.flatnonzero(colonne).mean())
        _, haut, _, bas = etendue(masque)
        if point is not None:
            h, l = point.shape
            y = haut - ECART_POINT["haut"] - h if place == "haut" else max(nu.base, bas) + ECART_POINT["bas"]
            nu.masque = poser(masque, point, centre - l // 2, y)
            _, haut, _, bas = etendue(nu.masque)
        nu.haut, nu.bas = (centre, haut - 24), (centre, max(bas, nu.base) + 24)
        self.ajouter(glyphe, nu, {"de": "composée", "corps": source["lettre"]})

    def regles(self):
        """La grammaire de la police : quelle forme à quelle place, et où s'attachent voisines et signes."""
        de_base = [g for g in self.lettres if g.count(".") == 1]
        fea = ["languagesystem DFLT dflt;", "languagesystem arab dflt;"]
        for forme in SUFFIXE.values():
            if subs := [f"  sub {g[:-5]} by {g};" for g in de_base if g.endswith(forme)]:
                fea.append(f"feature {forme} {{\n" + "\n".join(subs) + f"\n}} {forme};")

        contextes = []  # ce que le voisinage décide
        for variante, voisines in DEVANT.items():
            fin, suite = f".{variante.replace('-', '')}", " ".join(g for g in (nom(*v) for v in voisines) if g in self.lettres)
            if suite:
                contextes += [f"sub {g.removesuffix(fin)}' [{suite}] by {g};" for g in self.lettres if g.endswith(fin) and g.removesuffix(fin) in self.lettres]
        if {"uni0647.fina.apreslam", "uni0647.fina", "uni0644.init", "uni0644.medi", "uni0627.isol", "uni0627.fina"} <= self.lettres.keys():
            contextes.append("sub [uni0627.isol uni0627.fina] uni0644.init uni0644.medi uni0647.fina' by uni0647.fina.apreslam;")
        if contextes:
            fea.append("feature calt {\n  lookupflag IgnoreMarks;\n  " + "\n  ".join(contextes) + "\n} calt;")
        for second, premier in AUTRES.items():  # le second dessin d'un signe suit les lettres où le livret le met
            if second in self.porteurs and premier in self.porteurs:
                sur = " ".join(sorted(g for g, n in self.porteurs[second].items() if n > self.porteurs[premier].get(g, 0)))
                regles = [f"sub [{sur}]{' chadda' * n} {premier}' by {glyphe_signe(second)};" for n in range(1 + ("chadda" in self.marques))]
                fea.append("feature calt {\n  " + "\n  ".join(regles) + "\n} calt;")
        if {"uni0622.fina", "uni0627.fina", "uni0621.isol"} <= self.lettres.keys() and "madda" in self.marques:
            # Un alif avec madda et un « آ » sont le même texte pour l'ordinateur. Devant une hamza, le livret écrit alif et madda.
            fea.append("lookup alif_madda {\n  sub uni0622.fina by uni0627.fina madda;\n} alif_madda;\n"
                       "feature calt {\n  sub uni0622.fina' lookup alif_madda uni0621.isol;\n} calt;")
        for trait in sorted(set(CHOIX.values())):
            suffixes = tuple(f".{v}" for v, t in CHOIX.items() if t == trait)
            if subs := [f"  sub {g.rsplit('.', 1)[0]} by {g};" for g in self.lettres if g.endswith(suffixes) and g.rsplit(".", 1)[0] in self.lettres]:
                fea.append(f"feature {trait} {{\n" + "\n".join(subs) + f"\n}} {trait};")

        curs = ["feature curs {", "  lookupflag RightToLeft IgnoreMarks;"]
        for g, l in self.lettres.items():
            if l.droite or l.gauche:
                entree, sortie = ("<anchor {} {}>".format(*l.unites(p)) if p else "<anchor NULL>" for p in (l.droite, l.gauche))
                curs.append(f"  pos cursive {g} {entree} {sortie};")
        fea.append("\n".join([*curs, "} curs;"]))

        classe = {n: "BAS" if n in SOUS else "HAUT" for n in self.marques}
        if classe:
            fea.append("\n".join(f"markClass {glyphe_signe(n)} <anchor 0 0> @{c};" for n, c in sorted(classe.items())))
            fea.append("feature mark {\n" + "\n".join(
                f"  pos base {g}" + "".join(" <anchor {} {}> mark @{}".format(*l.unites(place), c)
                                            for c, place in (("HAUT", l.haut), ("BAS", l.bas)) if c in classe.values()) + ";"
                for g, l in self.lettres.items()) + "\n} mark;")
        paires = defaultdict(list)
        for dessous, dessus in self.attaches:
            if dessous["signe"] not in SOUS and dessus["signe"] not in SOUS:
                a, b = etendue(dessous["masque"]), etendue(dessus["masque"])
                paires[dessous["signe"]].append(((b[0] + b[2] - a[0] - a[2]) / 2, a[3] - b[3]))
        if paires:
            fea.append("feature mkmk {\n" + "\n".join(
                "  pos mark {} <anchor {} {}> mark @HAUT;".format(glyphe_signe(n), *(round(float(v) * UNITES) for v in np.median(ecarts, 0)))
                for n, ecarts in paires.items()) + "\n} mkmk;")
        return "\n\n".join(fea)

    def ecrire(self, chemin, famille, encres):
        cadre = TTGlyphPen(None)  # la case vide d'une forme qui manque
        for a, b in ((0, 1), (28, -1)):
            coins = [(60 + a, a), (60 + a, 420 - a), (360 - a, 420 - a), (360 - a, a)][::b]
            cadre.moveTo(coins[0])
            for c in coins[1:]:
                cadre.lineTo(c)
            cadre.closePath()
        vide = cadre.glyph()
        glyphes = {".notdef": vide, "space": TTGlyphPen(None).glyph()}
        chasses = {".notdef": 420, "space": ESPACE * UNITES}
        table = {0x20: "space", 0xA0: "space"}
        for liant, code in (("liant", 0x200D), ("separant", 0x200C)):  # sans dessin : ils montrent une forme isolément
            glyphes[liant], chasses[liant], table[code] = TTGlyphPen(None).glyph(), 0, liant
        for g in self.lettres:
            nominal = g.split(".")[0]
            glyphes[nominal], chasses[nominal] = vide, 420
            table[int(nominal[3:], 16)] = nominal
        if "uni0621.isol" in self.lettres:
            table[0x0621] = "uni0621.isol"  # la hamza seule ne se lie jamais : aucune règle de forme ne la touche
        table |= {code: f"uni{code:04X}" for code in AVANCES.values() if f"uni{code:04X}" in self.glyphes}
        glyphes |= self.glyphes
        chasses |= self.chasses
        table |= {code: glyphe_signe(n) for n, code in SIGNES.items() if n in self.signes}

        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder(list(glyphes))
        fb.setupCharacterMap(table)
        fb.setupGlyf(glyphes)
        fb.setupHorizontalMetrics({g: (c, fb.font["glyf"][g].xMin if fb.font["glyf"][g].numberOfContours else 0) for g, c in chasses.items()})
        fb.setupHorizontalHeader(ascent=1150, descent=-620)
        fb.setupNameTable({"familyName": famille, "styleName": "Regular", "psName": famille.replace(" ", "") + "-Regular",
                           "version": "0.1", "copyright": "Lettres tracées d'un livret imprimé. Essai privé, à ne pas diffuser."})
        fb.setupOS2(sTypoAscender=1150, sTypoDescender=-620, sTypoLineGap=0, usWinAscent=1150, usWinDescent=620,
                    ulUnicodeRange1=1 << 13, ulCodePageRange1=1 << 6)
        fb.setupPost()
        addOpenTypeFeaturesFromString(fb.font, self.regles())
        classes = fb.font["GDEF"].table.GlyphClassDef.classDefs
        classes |= {glyphe_signe(n): 3 for n in self.marques}
        fb.font["COLR"] = buildCOLR(self.couches, version=0)
        fb.font["CPAL"] = buildCPAL([[encres["rouge"]], [encres["noir"]]])
        chemin.parent.mkdir(parents=True, exist_ok=True)
        fb.save(chemin)


def couleurs(ligne):
    """Les deux encres, telles que la photo les montre."""
    image = np.asarray(ligne.image)
    return {c: (*(float(v) / 255 for v in np.median(image[m], 0)), 1.0) for c, m in ligne.encre.items()}


def texte_tape(lettres):
    """Ce qu'il faut taper pour retrouver ces lettres et leurs signes."""
    texte = ""
    for l in lettres:
        noms = [AUTRES.get(s["signe"], s["signe"]) for s in l["signes"]]
        texte += "ٱ" if "point-de-liaison" in noms else l["lettre"]
        if l["lettre"] != "آ":
            texte += "".join(chr((SIGNES | AVANCES)[n]) for n in noms if n in SIGNES or n in AVANCES)
    return texte


def encre_prise(lettres):
    """L'encre de plusieurs lettres d'une même ligne, remises à leur place."""
    toile = np.zeros((lettres[0]["masque"].shape[0], max(l["ecart"] + l["masque"].shape[1] for l in lettres)), bool)
    for l in lettres:
        for m in (l["masque"], *(s["masque"] for s in l["signes"])):
            toile[:, l["ecart"] : l["ecart"] + m.shape[1]] |= m
    return toile


def traits(mot):
    """Les choix de dessin à demander à la police pour ce mot."""
    return sorted({CHOIX[l["variante"]] for l in mot if l.get("variante") in CHOIX})


def largeur(chemin, mots):
    """La largeur d'une ligne tapée, en cadratins : ses mots, chacun avec ses traits, et les espaces."""
    def avance(texte, reglages=()):
        sortie = subprocess.run(["hb-shape", "-O", "json", f"--features={','.join(reglages)}", chemin, texte], check=True, capture_output=True, text=True).stdout
        return sum(g["ax"] for g in json.loads(sortie))
    return round((sum(avance(texte_tape(m), traits(m)) for m in mots) + avance(" ") * (len(mots) - 1)) / 1000, 3)


def rouge_des(mot):
    """Le rang de la première lettre rouge, ou rien. Une petite lettre collée devant un nom reste noire."""
    return next((i for i, l in enumerate(mot) if l["couleur"] == "rouge" and l["lettre"] != "ء"), None)


def par_mots(lettres):
    return [list(mot) for _, mot in groupby(lettres, key=lambda l: (l["beuyit"], l["hemistiche"], l["mot"]))]


def mesurer(chemin, lettres, temporaire):
    """Chaque mot, retapé avec la police, posé sur l'encre de la photo : la part commune."""
    def un(numero, mot):
        texte, sortie = texte_tape(mot), temporaire / f"{numero}.png"
        subprocess.run(["hb-view", f"--font-size={1000 // UNITES}", "--margin=20", "-O", "png", "-o", sortie,
                        *([f"--features={','.join(traits(mot))}"] if traits(mot) else []), chemin, f"--text={texte}"], check=True)
        tape = np.asarray(Image.open(sortie).convert("L")) < 200
        return {"beuyit": mot[0]["beuyit"], "hemistiche": mot[0]["hemistiche"], "texte": texte, "traits": traits(mot),
                "commun": round(float(ressemblance(cadrer(encre_prise(mot)), cadrer(tape), 40)), 3)}
    with ThreadPoolExecutor() as fils:
        return list(fils.map(un, *zip(*enumerate(par_mots(lettres)))))


def reperes(police, lettres, mots):
    """Trois accords, en médiane : la lettre de la police et celle de la photo, le mot retapé et la photo, le copiste et lui-même."""
    par_lettre = [float(ressemblance(cadrer(l["masque"]), cadrer(police.choisies[cle]["masque"])))
                  for cle, groupe in police.groupes.items() for l in groupe if l is not police.choisies[cle]]
    memes = defaultdict(list)
    for mot in par_mots(lettres):
        memes[texte_tape(mot)].append(cadrer(encre_prise(mot)))
    copiste = [float(ressemblance(a, b, 40)) for g in memes.values() for a, b in combinations(g, 2)]
    return {n: {"mediane": round(float(np.median(v)), 3), "combien": len(v)} for n, v in
            (("lettres", par_lettre), ("mots", [m["commun"] for m in mots]), ("copiste", copiste)) if v}


def chemin_svg(masque):
    stylo = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".removesuffix(".0"))
    contour(masque, stylo)
    return stylo.getCommands()


def images(ligne, lettres, prefixe):
    """La photo d'un demi-vers, et ses contours : un groupe par lettre, une couleur par groupe."""
    rangs = np.flatnonzero(encre_prise(lettres).any(1))
    haut, bas, largeur = max(rangs[0] - 24, 0), rangs[-1] + 24, ligne.image.width
    ligne.image.crop((0, haut, largeur, bas)).resize((1600, round((bas - haut) * 1600 / largeur)), Image.LANCZOS).save(f"{prefixe}-photo.webp", quality=82)
    groupes = ""
    for rang, l in enumerate(lettres):
        signes = "".join(f'<path data-signe="{s["signe"]}" opacity=".6" d="{chemin_svg(s["masque"])}"/>' for s in l["signes"])
        groupes += (f'<g id="lettre-{rang + 1}" data-lettre="{l["lettre"]}" data-forme="{l["forme"]}" data-encre="{l["couleur"]}" fill="{TEINTES[rang % len(TEINTES)]}"'
                    f' transform="translate({l["ecart"]} 0)"><path d="{chemin_svg(l["masque"])}"/>{signes}</g>\n')
    Path(f"{prefixe}-lettres.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {haut} {largeur} {bas - haut}" width="{largeur}" height="{bas - haut}">\n{groupes}</svg>\n')


def verifier_lettres(identifiant, lettres):
    """Les lettres découpées sont celles du texte imprimé, sauf dans un mot dont la différence est notée."""
    dossier = RACINE / "donnees" / identifiant
    notes = {(int(v["beuyit"]), int(v["hemistiche"]), int(v["mot"])) for v in csv.DictReader(open(dossier / "variantes.csv"))}
    texte = lire_texte(dossier)
    for (beuyit, n), mots in groupby(par_mots(lettres), key=lambda m: (m[0]["beuyit"], m[0]["hemistiche"])):
        lus, attendus = [texte_tape(m).replace("ٱ", "ا") for m in mots], texte[beuyit, n].split()
        faux = [r for r, (a, b) in enumerate(zip(lus, attendus), 1) if LETTRE.findall(a) != LETTRE.findall(b) and (beuyit, n, r) not in notes]
        if len(lus) != len(attendus) or faux:
            raise SystemExit(f"Beuyit {beuyit}, demi-vers {n} : les lettres découpées ne sont pas celles du texte, mots {faux}")


def preparer(identifiant, beuyit, dossier):
    """Le travail propre à un beuyit : découper, tracer, dessiner."""
    lignes, lettres = lire(identifiant, beuyit)
    traces, encres = [], couleurs(lignes[0])
    for n, ligne in enumerate(lignes, 1):
        siennes = [l for l in lettres if l["hemistiche"] == n]
        images(ligne, siennes, dossier / f"{beuyit:03d}-{n}")
        traces.append(float(fidelite(encre_prise(siennes))))
    return [ligne.alleger() for ligne in lignes], lettres, min(traces), encres


def fabriquer(identifiant):
    beuyits = sorted(int(f.stem[-3:]) for f in (RACINE / "donnees" / identifiant / "essais").glob("decoupe-*.json"))
    dossier = RACINE / "site" / "essais" / identifiant
    shutil.rmtree(dossier, ignore_errors=True)
    dossier.mkdir(parents=True)
    with ProcessPoolExecutor() as ouvriers:
        prets = list(ouvriers.map(preparer, [identifiant] * len(beuyits), beuyits, [dossier] * len(beuyits)))
    lignes, lettres = [l for p in prets for l in p[0]], [l for p in prets for l in p[1]]
    if restes := encre_oubliee(lignes):
        places = [f"beuyit {beuyits[(n - 1) // 2]}, demi-vers {(n - 1) % 2 + 1}, {couleur}, {x}, {y}" for n, couleur, x, y in restes]
        raise SystemExit("Encre qui n'est ni une lettre ni un signe :\n  " + "\n  ".join(places))
    verifier_lettres(identifiant, lettres)
    police, chemin = Police(lettres), dossier / "calligraphie.ttf"
    police.ecrire(chemin, f"{identifiant.capitalize()} Essai", prets[0][3])
    with tempfile.TemporaryDirectory() as temporaire:
        mots = mesurer(chemin, lettres, Path(temporaire)) if shutil.which("hb-view") else []
    formes_police = {f"{chr(int(g[3:7], 16))} {FORMES[g[8:]]}": origine for g, origine in police.origines.items() if g.count(".") == 1}
    formes_police.pop("ـ milieu", None)  # le trait d'allongement n'est pas une lettre
    signes = {chr(code): sum(police.signes_vus.get(m, 0) for m in (n, *(a for a, b in AUTRES.items() if b == n)))
              for n, code in (SIGNES | AVANCES).items() if n in police.signes}
    par_ligne = {(b, n): par_mots([l for l in p[1] if l["hemistiche"] == n]) for b, p in zip(beuyits, prets) for n in (1, 2)}
    with ThreadPoolExecutor() as fils:
        largeurs = dict(zip(par_ligne, fils.map(lambda ligne: largeur(chemin, ligne), par_ligne.values()))) if mots else {}
    essai = {"formes": formes_police, "signes": signes, "accords": reperes(police, lettres, mots), "beuyits": [
        {"beuyit": b, "trace": round(p[2], 4), "largeurs": [largeurs.get((b, n)) for n in (1, 2)], "mots": [m for m in mots if m["beuyit"] == b],
         "demi_vers": [[{"texte": texte_tape(m), "traits": traits(m), "rouge_des": rouge_des(m)} for m in par_ligne[b, n]] for n in (1, 2)]}
        for b, p in zip(beuyits, prets)]}
    (dossier / "essai.json").write_text(json.dumps(essai, ensure_ascii=False, indent=1))
    return essai, chemin


if __name__ == "__main__":
    essai, chemin = fabriquer(sys.argv[1])
    tirees = sum(o["de"] == "livret" for o in essai["formes"].values())
    print(f"{len(essai['beuyits'])} beuyits : {tirees} formes tirées du livret, {len(essai['formes']) - tirees} composées, {len(essai['signes'])} signes -> {chemin.relative_to(RACINE)}")
    for quoi, a in essai["accords"].items():
        print(f"  {quoi} : {a['mediane']:.0%} d'encre commune, médiane de {a['combien']}")
    for b in essai["beuyits"]:
        communs = [m["commun"] for m in b["mots"]]
        print(f"  beuyit {b['beuyit']} : tracé {b['trace']:.1%} de l'encre" + (f", {len(communs)} mots retapés, {min(communs):.0%} à {max(communs):.0%} d'encre commune" if communs else ""))
