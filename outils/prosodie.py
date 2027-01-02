"""La rime et le mètre d'un poème : deux contrôles qui ne regardent aucune image.

Une syllabe est brève (u) ou longue (-). Un mètre est une suite fixe des deux :
une voyelle oubliée ou un mot perdu la casse presque toujours. Cela ne prouve pas
que le texte est juste, cela dit où regarder.
"""
import re
import unicodedata

COURTES, DOUBLES = "\u064e\u064f\u0650", "\u064b\u064c\u064d"
CHADDA, SOUKOUN = "\u0651", "\u0652"
LETTRE_ET_SIGNES = re.compile(r"([^\W\d_])([\u064b-\u0655\u0670]*)")

# Rajaz : trois pieds par demi-vers. Les deux premières syllabes d'un pied varient, le dernier pied peut finir en « - - ».
METRES = {"rajaz": re.compile("[-u][-u]u-[-u][-u]u-[-u](?:[-u]u-|--)")}


def dit(vers):
    """Le vers comme il se prononce, là où l'écriture tait une voyelle longue."""
    vers = unicodedata.normalize("NFC", vers).replace("آ", "ءَا")
    vers = re.sub(r"(ل\u0651\u064e|ل\u064e\u0651)(ه[\u064e-\u0650])(?= |$)", r"\1ا\2", vers)  # la fin du nom d'Allah
    vers = re.sub(r"(?<!\S)هَذَا", "هَاذَا", vers)
    # Le pronom « h » de fin de mot s'allonge entre deux lettres qui portent une voyelle.
    return re.sub(r"([\u064e-\u0650]ه)([\u064f\u0650])(?= [^ا])",
                  lambda m: m[1] + m[2] + ("و" if m[2] == "\u064f" else "ي"), vers)


def scander(vers):
    """La suite des syllabes, « u » et « - ». La dernière compte toujours pour une longue."""
    suite = ""  # v : lettre avec voyelle, o : lettre sans voyelle
    lettres = [(l, s, i == 0) for mot in dit(vers).split() for i, (l, s) in enumerate(LETTRE_ET_SIGNES.findall(mot))]
    for i, (lettre, signes, debut) in enumerate(lettres):
        suivante = lettres[i + 1][1] if i + 1 < len(lettres) and not lettres[i + 1][2] else ""
        muette = not any(s in COURTES + DOUBLES for s in signes)
        if debut and i and muette and any(s in DOUBLES for s in lettres[i - 1][1]):
            suite = suite[:-1] + "v"  # devant une lettre muette, le « n » du tanwin prend une voyelle
        if lettre == "ا" and not signes and debut:  # alif de liaison : muet, sauf en tête du vers
            suite += "v" if i == 0 else ""
        elif lettre == "ل" and not signes and CHADDA in suivante:
            pass  # le lam de l'article se fond dans la lettre doublée
        else:
            suite += "o" * (CHADDA in signes)
            suite += "v" if any(s in COURTES for s in signes) else "vo" if any(s in DOUBLES for s in signes) else "o"
    suite = re.sub("o+", "o", suite.rstrip("o") + "o")
    return suite.replace("vo", "-").replace("v", "u")


def rime(vers):
    """La dernière lettre et sa voyelle. Une voyelle longue finale compte comme la brève : elle se chante pareil."""
    lettres = LETTRE_ET_SIGNES.findall(unicodedata.normalize("NFC", vers))
    lettre, signes = lettres[-1]
    if not signes and lettre in "اىوي" and len(lettres) > 1:
        lettre, signes = lettres[-2]
    return lettre, next((s for s in signes if s in COURTES + SOUKOUN), "")
