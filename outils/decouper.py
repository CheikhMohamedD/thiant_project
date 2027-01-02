"""Sépare les lettres d'un beuyit calligraphié, là où une personne a posé les coupures.

Dans un mot, les lettres se touchent. Le fichier essais/decoupe-<beuyit>.json dit où couper,
et quel morceau d'encre est quelle lettre. L'outil coupe, puis vérifie que rien ne reste sur la page.
"""
import json
from collections import defaultdict

import numpy as np
from PIL import Image

from correspondance import RACINE, verifier_empreinte
from encre import etiqueter, separer
from redresser import HAUTEUR, redresser

RECOUVREMENT = 8  # deux voisines débordent un peu l'une sur l'autre : pas de fente entre elles
MARGE = 80  # blanc gardé autour d'une lettre et de ses signes


def ligne_agrandie(identifiant, demi_vers, echelle):
    """La ligne, prise dans la photo d'origine et remise à plat une seule fois."""
    temoin = json.loads((RACINE / "donnees" / identifiant / "khassida.json").read_text())["temoins"]["calligraphie"]
    photo = next(p for p in temoin["photos"] if p["page"] == demi_vers["page"])
    source = RACINE / temoin["dossier"] / photo["fichier"]
    verifier_empreinte(source, photo["sha256"])
    haut, bas = demi_vers["bande"]
    return redresser(Image.open(source), photo["cadre"], (haut / HAUTEUR, bas / HAUTEUR), echelle)[0]


class Ligne:
    """L'encre d'un demi-vers, coupée en lettres et en signes."""

    def __init__(self, image, demi_vers, echelle):
        self.image, self.encre = image, separer(image)
        base = demi_vers["ligne_de_base"]  # un nombre, ou deux si la photo penche : à gauche et à droite
        self.bases = base if isinstance(base, list) else [base, base]
        self.coupes = demi_vers["coupes"]  # {nom: [x, haut, bas]}, et un second x en bas si la coupure penche
        self.page, self.haut = demi_vers["page"], demi_vers["bande"][0] * echelle
        self.voisins = demi_vers.get("voisins", [])  # encre d'un autre beuyit, vue et laissée
        self.pris = np.zeros(image.size[::-1], bool)
        self.entiers = {couleur: etiqueter(m) for couleur, m in self.encre.items()}
        self.morceaux = {}
        for couleur, m in self.encre.items():
            coupe = m.copy()
            for nom in self.coupes:
                coupe[self.trait(nom)] = False
            for x0, y0, x1, y1 in demi_vers.get("fentes", []):  # deux dessins qui se touchent sans être liés
                coupe[y0:y1, x0:x1] = False
            self.morceaux[couleur] = etiqueter(coupe)

    def base(self, x):
        gauche, droite = self.bases
        return round(gauche + (droite - gauche) * x / self.image.width)

    def trait(self, nom):
        """Les points d'une coupure, de haut en bas."""
        x, haut, bas, *pied = self.coupes[nom]
        ys = np.arange(haut, bas)
        return ys, np.round(np.linspace(x, pied[0] if pied else x, bas - haut)).astype(int)

    def morceau(self, x, y, coupes=()):
        """(couleur, masque) du morceau qui contient ce point, prolongé un peu au-delà de ses coupures."""
        for couleur, etiquettes in self.morceaux.items():
            if etiquettes[y, x]:
                masque = etiquettes == etiquettes[y, x]
                for nom in coupes:
                    ys, xs = self.trait(nom)
                    for ecart in range(-RECOUVREMENT, RECOUVREMENT + 1):
                        masque[ys, xs + ecart] |= self.encre[couleur][ys, xs + ecart]
                self.pris |= masque
                return couleur, masque
        raise SystemExit(f"Pas d'encre au point {x}, {y}")

    def jonction(self, nom):
        """Le milieu du trait à l'endroit de la coupure : c'est là que la lettre voisine s'attache."""
        ys, xs = self.trait(nom)
        encre = np.flatnonzero(self.encre["noir"][ys, xs] | self.encre["rouge"][ys, xs])
        milieu = (encre[0] + encre[-1]) / 2
        return xs[int(milieu)], ys[0] + milieu

    def alleger(self):
        """Ne garde que ce qui sert à comparer les lignes entre elles."""
        self.restes = self.oublies()
        del self.image, self.encre, self.entiers, self.morceaux
        return self

    def oublies(self):
        """[(couleur, ys, xs)] : les morceaux entiers de l'image qu'aucune lettre ni aucun signe n'a pris."""
        if hasattr(self, "restes"):
            return self.restes
        reste = []
        for couleur, etiquettes in self.entiers.items():
            for n in np.unique(etiquettes)[1:]:
                m = etiquettes == n
                ys, xs = np.nonzero(m)
                touche = ys.min() == 0 or ys.max() == m.shape[0] - 1 or xs.min() == 0 or xs.max() == m.shape[1] - 1
                if m.sum() > 250 and not touche and not (m & self.pris).any():
                    reste.append((couleur, ys, xs))
        return reste


def encre_oubliee(lignes):
    """Les images de deux lignes voisines se recouvrent : l'encre prise par l'une n'est pas oubliée par l'autre."""
    restes = []
    for n, ligne in enumerate(lignes, 1):
        for couleur, ys, xs in ligne.oublies():
            prise = False
            for autre in lignes:
                v = ys + ligne.haut - autre.haut
                dedans = (v >= 0) & (v < autre.pris.shape[0])
                prise |= autre is not ligne and autre.page == ligne.page and autre.pris[v[dedans], xs[dedans]].any()
            place = [int(np.median(xs)), int(np.median(ys))]
            if not prise and place not in ligne.voisins:
                restes.append((n, couleur, *place))
    return restes


def fenetre(lettre, largeur):
    """Garde la colonne de la page où se trouvent la lettre et ses signes. « ecart » dit où elle commence."""
    masques = [lettre["masque"], *(s["masque"] for s in lettre["signes"])]
    colonnes = np.flatnonzero(np.any(masques, 0).any(0))
    x0, x1 = max(colonnes[0] - MARGE, 0), min(colonnes[-1] + MARGE, largeur)
    decale = {c: (lettre[c][0] - x0, lettre[c][1]) if lettre[c] else None for c in ("droite", "gauche")}
    return lettre | decale | {"ecart": int(x0), "masque": lettre["masque"][:, x0:x1].copy(), "nu": lettre["nu"][:, x0:x1].copy(),
                              "signes": [s | {"masque": s["masque"][:, x0:x1].copy()} for s in lettre["signes"]]}


def lire(identifiant, beuyit):
    """Chaque lettre du beuyit : son masque, ses jonctions, ses signes, la hauteur de sa ligne."""
    fiche = json.loads((RACINE / "donnees" / identifiant / "essais" / f"decoupe-{beuyit:03d}.json").read_text())
    lignes, lettres = [], []
    for demi in fiche["demi_vers"]:
        ligne = Ligne(ligne_agrandie(identifiant, demi, fiche["echelle"]), demi, fiche["echelle"])
        lignes.append(ligne)
        for rang, l in enumerate(demi["lettres"]):
            coupes = [l[c] for c in ("coupe_droite", "coupe_gauche") if c in l]
            couleur, masque = ligne.morceau(*l["dans"], coupes)
            nu = masque  # la lettre sans ses points
            for point in l.get("points", []):
                masque = masque | ligne.morceau(*point)[1]
            signes = [{"signe": s["signe"], "masque": np.any([ligne.morceau(*p)[1] for p in (s["dans"], *s.get("suite", []))], 0)} for s in l["signes"]]
            lettres.append(fenetre(l | {
                "beuyit": beuyit, "hemistiche": demi["hemistiche"], "rang": rang, "couleur": couleur, "masque": masque, "nu": nu, "signes": signes,
                "base": ligne.base(l["dans"][0]),
                "droite": ligne.jonction(l["coupe_droite"]) if "coupe_droite" in l else None,
                "gauche": ligne.jonction(l["coupe_gauche"]) if "coupe_gauche" in l else None}, ligne.image.width))
    return lignes, lettres


def cadrer(masque):
    ys, xs = np.nonzero(masque)
    return masque[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]


def ressemblance(un, deux, jeu=12):
    """Part d'encre commune de deux dessins cadrés, posés centre sur centre, à quelques pixels de décalage près."""
    a, b = np.zeros((2, *(max(t) + 2 * jeu for t in zip(un.shape, deux.shape))), bool)
    for toile, dessin in ((a, un), (b, deux)):
        y, x = ((t - d) // 2 for t, d in zip(toile.shape, dessin.shape))
        toile[y : y + dessin.shape[0], x : x + dessin.shape[1]] = dessin
    total, meilleur = a.sum() + b.sum(), 0
    for dy in range(-jeu, jeu + 1, 4):
        for dx in range(-jeu, jeu + 1, 4):
            meilleur = max(meilleur, (a & np.roll(b, (dy, dx), (0, 1))).sum())
    return meilleur / (total - meilleur)


def familles(lettres):
    groupes = defaultdict(list)
    for l in lettres:
        groupes[l["lettre"], l["forme"], l.get("variante", "")].append(l)
    return groupes
