"""Écrit en lettres latines un vers arabe qui porte ses voyelles. Règle par règle, sans dictionnaire.

La forme savante garde chaque lettre distincte. La forme à lire est pour un lecteur français.
Le résultat suit le texte : une voyelle fausse dans le texte donne une voyelle fausse ici.
"""
import re

from prosodie import CHADDA, LETTRE_ET_SIGNES, SOUKOUN, dit

SAVANTE = dict(zip("بتثجحخدذرزسشصضطظعغفقكلمنهوي",
                   ["b", "t", "ṯ", "ǧ", "ḥ", "ḫ", "d", "ḏ", "r", "z", "s", "š", "ṣ", "ḍ", "ṭ", "ẓ", "ʿ", "ġ", "f", "q", "k", "l", "m", "n", "h", "w", "y"]))
A_LIRE = SAVANTE | {"ث": "th", "ج": "dj", "ح": "h", "خ": "kh", "ذ": "dh", "ش": "ch", "ص": "s", "ض": "d", "ط": "t", "ظ": "dh", "ع": "'", "غ": "gh"}
BREVES = {"\u064e": "a", "\u064f": "u", "\u0650": "i"}
TANWINS = {"\u064b": "an", "\u064c": "un", "\u064d": "in"}
PREFIXE = re.compile("[وفبك][\u064e\u0650](?=[اٱ]ل(?![\u064e-\u0651]))")
LONGUES = {"a": "ā", "u": "ū", "i": "ī"}


def mot_latin(mot, table, liaison):
    """liaison : le mot d'avant finit par une voyelle, l'alif de liaison se tait."""
    if PREFIXE.match(mot):  # « et », « donc », « par », « comme » : une lettre collée devant l'article
        return f"{table[mot[0]]}{BREVES[mot[1]]}-{mot_latin(mot[2:], table, True)}"
    lettres, sortie, article = LETTRE_ET_SIGNES.findall(mot), "", ""
    if len(lettres) > 2 and lettres[0][0] in "اٱ" and lettres[1][0] == "ل" and not set(lettres[1][1]) & (BREVES.keys() | {CHADDA}):
        premiere = lettres[2][0]  # la lettre solaire prend la place du lam, sauf si le lam se prononce
        lam = "l" if CHADDA not in lettres[2][1] or premiere == "ل" else table[premiere]
        article, lettres = ("" if liaison else "a") + lam + "-", lettres[2:]
        lettres[0] = lettres[0][0], lettres[0][1].replace(CHADDA, "")
    for i, (lettre, signes) in enumerate(lettres):
        voyelle = next((BREVES[s] for s in signes if s in BREVES), next((TANWINS[s] for s in signes if s in TANWINS), ""))
        if lettre in "اٱ" and i == 0 and not article:
            sortie += voyelle or ("" if liaison else "a" if mot.startswith(("ال", "ٱل")) else "i")
        elif lettre in "اٱ" and not voyelle and i + 1 < len(lettres) and SOUKOUN in lettres[i + 1][1]:
            pass  # alif de liaison après une petite lettre collée devant
        elif not voyelle and CHADDA not in signes and sortie[-1:] in LONGUES and (lettre in "اىٱ" or (lettre, sortie[-1]) in {("و", "u"), ("ي", "i"), ("ى", "i")}):
            sortie = sortie[:-1] + LONGUES[sortie[-1]]
        elif lettre in "اى" and not voyelle:
            pass  # l'alif qui suit un tanwin, ou qui reste muet
        else:
            consonne = "" if lettre in "أإ" and not sortie else "ʾ" if lettre in "ءأإؤئ" else ("t" if voyelle else "h") if lettre == "ة" else table[lettre]
            sortie += consonne * (1 + (CHADDA in signes)) + voyelle
    return article + sortie


def translitterer(vers, table=SAVANTE):
    mots = []
    for mot in dit(vers).split():
        mots.append(mot_latin(mot, table, bool(mots) and mots[-1][-1] in "aiuāīū"))
    latin = " ".join(mots)
    if table is A_LIRE:
        for a, b in (("ll-l", "l-l"), ("ū", "oû"), ("u", "ou"), ("ā", "â"), ("ī", "î"), ("ʾ", "'")):
            latin = latin.replace(a, b)
        latin = re.sub(r"(?<=[aâiîoûu])s(?=[aâiîoûu])", "ss", latin)
    return latin
