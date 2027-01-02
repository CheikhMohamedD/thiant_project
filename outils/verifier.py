"""Contrôle le texte décodé de l'imprimé. S'arrête à la première règle non respectée.

    .venv/bin/python outils/verifier.py wakana-haqqan            contrôles sur le texte
    .venv/bin/python outils/verifier.py wakana-haqqan --image    second avis sur les images (macOS)

La fiche dit quels contrôles ce poème permet : « acrostiche », ou « metre » avec la rime.
"""
import csv
import json
import subprocess
import sys
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher

from correspondance import RACINE
from prosodie import METRES, rime, scander

LETTRES = set("ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىي\u06ba\u06d2")
SIGNES = set("\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0654\u0670\u06e5\u06e6")
SUPPORT = "\u0640"  # seulement sous une hamza sans lettre
VOYELLES = set("\u064b\u064c\u064d\u064e\u064f\u0650\u0652")
SANS_SUITE = set("ءاآأإدذرزوؤةى\u06ba\u06d2")  # ne s'attachent pas à la lettre suivante


def lire_texte(dossier):
    texte = {}
    for ligne in (dossier / "imprime.txt").read_text().splitlines():
        _, beuyit, demi, vers = ligne.split("|")
        texte[int(beuyit), int(demi)] = vers
    return texte


def exiger(condition, message):
    if not condition:
        sys.exit(f"ÉCHEC : {message}")


def lettres_de(texte):
    return [c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) == "Lo"]


def controler_texte(dossier):
    texte = lire_texte(dossier)
    attendus = [(int(l["beuyit"]), int(l["hemistiche"])) for l in csv.DictReader(open(dossier / "correspondance.csv"))]
    exiger(list(texte) == attendus, "les demi-vers ne sont pas ceux de correspondance.csv")
    for cle, vers in texte.items():
        exiger(vers and vers == " ".join(vers.split()), f"{cle} : vide ou espaces en trop")
        exiger(vers == unicodedata.normalize("NFC", vers), f"{cle} : pas en NFC")
        inconnus = set(vers) - LETTRES - SIGNES - {" ", SUPPORT}
        exiger(not inconnus, f"{cle} : caractères non autorisés {inconnus}")
        for i, c in enumerate(vers):
            exiger(c != SUPPORT or "\u0654" in vers[i + 1 : i + 3], f"{cle} : allongement sans hamza")
        voyelles = 0
        for c in vers:
            voyelles = 0 if c in LETTRES or c in (" ", SUPPORT) else voyelles + (c in VOYELLES)
            exiger(voyelles < 2, f"{cle} : deux voyelles sur une lettre dans « {vers} »")
    print(f"Texte : {len(texte)} demi-vers, caractères et voyelles conformes")
    return texte


def controler_acrostiche(dossier, texte):
    """La première lettre de chaque beuyit doit suivre l'acrostiche de la fiche."""
    phrases = json.loads((dossier / "khassida.json").read_text())["acrostiche"]
    for phrase in phrases:
        debut, fin = phrase["beuyits"]
        premieres = "".join(lettres_de(texte[b, 1])[0] for b in range(debut, fin + 1))
        exiger(premieres == phrase["lettres"], f"acrostiche des beuyits {debut} à {fin} : {premieres}")
    print(f"Acrostiche : {len(phrases)} phrases, beuyits 1 à {phrases[-1]['beuyits'][1]}")


def controler_rimes(texte):
    """Dans ces poèmes, les deux moitiés d'un beuyit riment entre elles."""
    beuyits = sorted({b for b, _ in texte})
    fausses = [b for b in beuyits if rime(texte[b, 1]) != rime(texte[b, 2])]
    exiger(not fausses, f"rime différente aux beuyits {fausses}")
    print(f"Rime : {len(beuyits)} beuyits, les deux moitiés riment")


def controler_metre(texte, nom):
    faux = {cle: scander(vers) for cle, vers in texte.items() if not METRES[nom].fullmatch(scander(vers))}
    exiger(not faux, f"{len(faux)} demi-vers hors du mètre {nom} : {faux}")
    print(f"Mètre {nom} : {len(texte)} demi-vers")


def controler_positions(dossier, texte):
    """La forme dessinée (début, milieu, fin, seul) doit être celle que la lettre prend à cette place du mot."""
    fiches = {}
    for l in csv.DictReader(open(dossier / "imprime-lettres.csv")):
        fiches.setdefault((int(l["beuyit"]), int(l["hemistiche"])), []).append(l)
    formes, ecarts = Counter(), []
    for cle, vers in texte.items():
        lettres = fiches[cle]
        mots = {}
        for l in lettres:
            mots[l["mot"]] = mots.get(l["mot"], "") + l["lettre"] + l["signes"]
        exiger(unicodedata.normalize("NFC", " ".join(mots.values())) == vers, f"{cle} : le détail ne redonne pas le texte")
        for i, l in enumerate(lettres):
            avant = lettres[i - 1] if i and lettres[i - 1]["mot"] == l["mot"] else None
            apres = lettres[i + 1] if i + 1 < len(lettres) and lettres[i + 1]["mot"] == l["mot"] else None
            lie_avant = bool(avant) and avant["lettre"] not in SANS_SUITE and l["lettre"] != "ء"
            lie_apres = bool(apres) and l["lettre"] not in SANS_SUITE and apres["lettre"] != "ء"
            attendue = {(0, 0): "seul", (0, 1): "debut", (1, 1): "milieu", (1, 0): "fin"}[lie_avant, lie_apres]
            formes[l["forme"]] += 1
            if attendue != l["forme"]:
                ecarts.append(f"{cle} mot {l['mot']} : {l['lettre']} dessiné « {l['forme']} », attendu « {attendue} »")
    exiger(not ecarts, f"{len(ecarts)} positions\n" + "\n".join(ecarts[:30]))
    print(f"Positions : {sum(formes.values())} lettres à la bonne forme, {dict(formes)}")


def second_avis(dossier, texte):
    """Compare avec la lecture des images par macOS. Informatif : cet outil ignore le noun sans point et le ya couché."""
    images = sorted((RACINE / "site" / "vignettes" / dossier.name).glob("*-i.webp"))
    source, lecteur = RACINE / "outils" / "relecture.swift", RACINE / ".pages" / "relecture"
    if not lecteur.exists() or lecteur.stat().st_mtime < source.stat().st_mtime:
        subprocess.run(["swiftc", "-O", source, "-o", lecteur], check=True)
    with ThreadPoolExecutor(4) as file:
        sorties = file.map(lambda i: subprocess.run([lecteur, *images[i::4]], check=True, capture_output=True, text=True).stdout, range(4))
        lues = dict(l.split("|", 1) for s in sorties for l in s.splitlines())
    unifier = str.maketrans({"ى": "ي", "ة": "ه", "ی": "ي", "ک": "ك", "ء": None, "\u06e5": None, "\u06e6": None})
    lettres = communes = ignorees = 0
    a_regarder = []
    for (b, d), vers in texte.items():
        decode = "".join(lettres_de(vers.translate(unifier)))
        lu = "".join(lettres_de(lues[f"{b:03d}-{d}-i.webp"].translate(unifier).replace("\u06d2", "ي")))
        lettres += len(decode)
        for op, i, j, p, q in SequenceMatcher(None, decode, lu, autojunk=False).get_opcodes():
            if op == "equal":
                communes += j - i
            elif op != "insert" and set(decode[i:j]) <= {"\u06ba", "\u06d2"}:
                ignorees += j - i
            else:
                a_regarder.append(f"{b}|{d} : décodé « {decode[i:j]} », lu « {lu[p:q]} »")
    print(f"Second avis : {communes} lettres identiques sur {lettres}, {ignorees} noun sans point ou ya couché, "
          f"{len(a_regarder)} endroits à regarder")
    print("\n".join("  " + x for x in a_regarder))


if __name__ == "__main__":
    arguments = [a for a in sys.argv[1:] if not a.startswith("--")]
    dossier = RACINE / "donnees" / (arguments[0] if arguments else "wakana-haqqan")
    fiche = json.loads((dossier / "khassida.json").read_text())
    texte = controler_texte(dossier)
    if (dossier / "imprime-lettres.csv").exists():  # un PDF avec sa table Unicode ne dit pas la forme dessinée
        controler_positions(dossier, texte)
    if "acrostiche" in fiche:
        controler_acrostiche(dossier, texte)
    if "metre" in fiche:
        controler_rimes(texte)
        controler_metre(texte, fiche["metre"])
    if "--image" in sys.argv:
        second_avis(dossier, texte)
