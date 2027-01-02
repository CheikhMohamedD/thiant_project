"""La forme de chaque lettre d'un texte tapé : seule, au début, au milieu ou à la fin de son groupe lié.

Sert à savoir si une police tirée de la calligraphie peut écrire un texte, et ce qui lui manque.
"""
import re
import unicodedata
from collections import Counter

SANS_SUITE = set("اأإآٱدذرزوؤةىے")  # elles s'attachent à la lettre d'avant, jamais à la suivante
ALLONGE = "\u0640"
LETTRE = re.compile(r"[ء-غف-يٱںے]")
SIGNE = re.compile(r"[\u064b-\u0655\u0670\u06e2\u06e5\u06e6]")


def formes(mot):
    """[(lettre, forme)] dans l'ordre de lecture. Un trait d'allongement lie, mais n'est pas une lettre."""
    lettres = [c for c in unicodedata.normalize("NFC", mot) if LETTRE.match(c) or c == ALLONGE]
    sorties, lie = [], False
    for i, c in enumerate(lettres):
        suite = i + 1 < len(lettres) and c != "ء" and c not in SANS_SUITE and lettres[i + 1] != "ء"
        if c != ALLONGE:
            sorties.append((c, {(0, 0): "seul", (0, 1): "debut", (1, 1): "milieu", (1, 0): "fin"}[lie and c != "ء", suite]))
        lie = suite
    return sorties


def par_mot(vers):
    return [formes(mot) for texte in vers.values() for mot in texte.split()]


def couverture(vers, connues, signes=""):
    """Ce que des formes et des signes connus permettent d'écrire. vers : {(beuyit, hemistiche): texte}."""
    portes = Counter(s for texte in vers.values() for s in SIGNE.findall(unicodedata.normalize("NFC", texte)))
    mots, connues = par_mot(vers), set(connues)
    besoin = Counter(p for mot in mots for p in mot)
    return {
        "lettres": besoin.total(), "lettres_ecrites": sum(n for p, n in besoin.items() if p in connues),
        "formes": len(besoin), "formes_connues": len(besoin.keys() & connues),
        "mots": len(mots), "mots_ecrits": sum(set(mot) <= connues for mot in mots),
        "signes": portes.total(), "signes_ecrits": sum(n for s, n in portes.items() if s in signes),
        "signes_manquants": [(s, n) for s, n in portes.most_common() if s not in signes],
        "manquent": [(*p, n) for p, n in besoin.most_common() if p not in connues],
    }


def a_decouper(vers, connues):
    """[(beuyit, part des lettres écrites après lui)] : chacun est choisi pour ce qu'il débloque dans tout le texte."""
    besoin = Counter(p for mot in par_mot(vers) for p in mot)
    par_beuyit = {}
    for (beuyit, _), texte in vers.items():
        par_beuyit.setdefault(beuyit, set()).update(p for mot in texte.split() for p in formes(mot))
    acquises, suite = set(connues), []
    while manque := set(besoin) - acquises:
        choix = max(par_beuyit, key=lambda b: (sum(besoin[p] for p in par_beuyit[b] & manque), -b))
        acquises |= par_beuyit[choix]
        suite.append((choix, sum(n for p, n in besoin.items() if p in acquises) / besoin.total()))
    return suite
