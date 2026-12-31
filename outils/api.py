"""Écrit l'API ouverte : des fichiers JSON dans api/v1, à lire tels quels.

Un texte n'y entre que s'il est VALIDE dans la fiche, avec le nom et la date.

    .venv/bin/python outils/api.py               écrit les fichiers
    .venv/bin/python outils/api.py --verifier    échoue s'ils ne sont plus à jour
"""
import csv
import json
import sys
from collections import defaultdict

from correspondance import RACINE, empreinte_du_temoin

SORTIE = RACINE / "api" / "v1"
STATUTS = ("ABSENT", "BROUILLON", "A_VALIDER", "VALIDE")


def textes_publies(dossier, fiche):
    """{(beuyit, demi-vers): {type: texte}}, pour les seuls textes validés par une personne."""
    publies = defaultdict(dict)
    for genre, statut in fiche["textes"].items():
        if statut not in STATUTS:
            sys.exit(f"{fiche['id']} : statut inconnu, {statut}")
        if statut != "VALIDE":
            continue
        validation = fiche.get("validations", {}).get(genre) or {}
        if not (validation.get("par") and validation.get("date")):
            sys.exit(f"{fiche['id']} : le texte « {genre} » est VALIDE sans nom ni date dans « validations »")
        for ligne in (dossier / f"{genre}.txt").read_text().splitlines():
            _, beuyit, demi, texte = ligne.split("|")
            publies[int(beuyit), int(demi)][genre] = texte
    return publies


def khassida(dossier):
    fiche = json.loads((dossier / "khassida.json").read_text())
    textes = textes_publies(dossier, fiche)
    beuyits = defaultdict(list)
    for l in csv.DictReader((dossier / "correspondance.csv").read_text().splitlines()):
        beuyit, demi = int(l["beuyit"]), int(l["hemistiche"])
        beuyits[beuyit].append({
            "numero": demi,
            "sources": {
                "calligraphie": {"page": int(l["calligraphie_page"]), "ligne": int(l["calligraphie_ligne"])},
                "imprime": {"page": int(l["imprime_page"]), "ligne": int(l["imprime_ligne"]), "cote": l["imprime_cote"]},
            },
            "textes": textes.get((beuyit, demi), {}),
        })
    resume = {c: fiche[c] for c in ("id", "titre", "titre_statut", "titre_arabe", "textes")}
    return resume | {
        "validations": fiche.get("validations", {}),
        "temoins": {nom: {"nature": t["nature"], "pages": t["pages"], "sha256": empreinte_du_temoin(t)} for nom, t in fiche["temoins"].items()},
        "beuyits": [{"numero": n, "hemistiches": h} for n, h in sorted(beuyits.items())],
    }


def fichiers(donnees=RACINE / "donnees"):
    """Chaque fichier de l'API et son contenu."""
    completes = [khassida(f.parent) for f in sorted(donnees.glob("*/khassida.json"))]
    liste = [{"id": k["id"], "titre": k["titre"], "titre_statut": k["titre_statut"], "beuyits": len(k["beuyits"]),
              "textes": k["textes"], "adresse": f"khassidas/{k['id']}.json"} for k in completes]
    caracteres = [{"type": a["type"], "caractere": a["caractere"], "unicode": f"U+{ord(a['caractere']):04X}", "nom": a["nom"],
                   "son": a["son"], "calligraphie": a["calligraphie"] or None} for a in csv.DictReader((donnees / "alphabet.csv").read_text().splitlines())]
    contenus = {"khassidas.json": {"khassidas": liste},
                "caracteres.json": {"statut": "A_VALIDER", "caracteres": caracteres}}
    contenus |= {f"khassidas/{k['id']}.json": k for k in completes}
    return {nom: json.dumps(c, ensure_ascii=False, indent=1) + "\n" for nom, c in contenus.items()}


def main():
    attendus = fichiers()
    presents = {str(f.relative_to(SORTIE)): f for f in SORTIE.rglob("*.json")}
    if "--verifier" in sys.argv:
        ecarts = [n for n in attendus.keys() | presents.keys()
                  if n not in attendus or n not in presents or presents[n].read_text() != attendus[n]]
        if ecarts:
            sys.exit(f"API pas à jour, relancer outils/api.py : {', '.join(sorted(ecarts))}")
    else:
        for nom in presents.keys() - attendus.keys():
            presents[nom].unlink()
        for nom, contenu in attendus.items():
            (SORTIE / nom).parent.mkdir(parents=True, exist_ok=True)
            (SORTIE / nom).write_text(contenu)
    print(f"API : {len(attendus)} fichiers dans api/v1")


if __name__ == "__main__":
    main()
