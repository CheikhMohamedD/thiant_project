"""Fabrique le site à partir de docs/, de donnees/ et de api/.

Sans les PDF, le site se fabrique sans leurs images et sans le texte non validé.

    .venv/bin/python outils/site.py
"""
import csv
import html
import json
import re
import shutil
import sys

import markdown
from PIL import Image

from caracteres import tableaux
from correspondance import RACINE
from verifier import lire_texte

NOM = "ThiAnt Project"
DOCS, SITE = RACINE / "docs", RACINE / "site"
KHASSIDA = "wakana-haqqan"
RESERVE = ("Les images des PDF et le texte non validé ne sont pas publiés. Cette page est complète sur un ordinateur "
           "qui a les PDF.")

# La colonne de gauche. Les autres pages se trouvent par « Toutes les pages ».
MENU = {
    "Navigation": [("index", "Accueil"), ("projet", "Le projet"), ("jalons/index", "Jalons"),
                   ("mises-a-jour", "Mises à jour"), ("ressources", "Ressources"),
                   ("contribuer", "Contribuer"), ("pages", "Toutes les pages")],
    "Khassidas": [("comparer", "Comparer"), ("types-de-texte", "Types de texte"),
                  ("caracteres", "Tableau des caractères"), ("lettres", "Lettres et signes"),
                  ("calligraphie-numerique", "Calligraphie numérique"), ("telechargement", "Téléchargement"),
                  ("lire-un-pdf", "Quels PDF sait-on lire ?"),
                  ("api", "API ouverte"),
                  ("licence", "Licence et sources"), ("lien-thiant", "Lien avec Thiant")],
}

GABARIT = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre} - {nom}</title>
<link rel="icon" href="{racine}images/marque.svg">
<link rel="stylesheet" href="{racine}style.css">
</head>
<body>
<a class="saut" href="#contenu">Aller au contenu</a>
<header>
<a class="marque" href="{racine}index.html"><img src="{racine}images/marque.svg" alt="" width="56" height="56"><span><b>{nom}</b>Documents</span></a>
<button type="button" aria-expanded="false" aria-controls="menu">Menu</button>
</header>
<div class="corps">
<nav id="menu" aria-label="Pages">{menu}</nav>
<main id="contenu">{sommaire}{contenu}</main>
</div>
<script>
const b = document.querySelector("header button"), m = document.getElementById("menu");
b.onclick = () => b.setAttribute("aria-expanded", m.classList.toggle("ouvert"));
</script>
</body>
</html>
"""


def lire(chemin):
    md = markdown.Markdown(extensions=["tables", "toc", "meta", "fenced_code", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "2"}})
    contenu = md.convert(chemin.read_text())
    titre = re.search(r"<h1[^>]*>(.*?)</h1>", contenu)
    return {
        "nom": str(chemin.relative_to(DOCS).with_suffix("")),
        "titre": re.sub("<.*?>", "", titre[1]) if titre else sys.exit(f"Titre absent : {chemin}"),
        "contenu": contenu,
        "sections": md.toc_tokens,
        "meta": {cle: " ".join(v) for cle, v in md.Meta.items()},
    }


def rang(chemin):
    """J2 avant J10."""
    return [int(n) if n.isdigit() else n for n in re.split(r"(\d+)", str(chemin))]


def tableau_jalons(pages, racine):
    lignes = "".join(
        f'<tr><td><a href="{racine}{p["nom"]}.html">{p["titre"]}</a></td>'
        f'<td>{p["meta"]["statut"]}</td><td class="date">{p["meta"]["date"]}</td><td>{p["meta"]["resume"]}</td></tr>'
        for p in pages if re.match(r"jalons/J\d", p["nom"]))
    return f"<table><thead><tr><th>Jalon</th><th>État</th><th>Date</th><th>Résultat</th></tr></thead><tbody>{lignes}</tbody></table>"


def liste_pages(pages):
    triees = sorted((p for p in pages if p["nom"] != "jalons/modele"), key=lambda p: p["titre"].lower())
    return "<ul>" + "".join(f'<li><a href="{p["nom"]}.html">{p["titre"]}</a></li>' for p in triees) + "</ul>"


def page_comparer_sans_images(fiche, vers):
    rangees = "".join(
        f'<tr id="b{un["beuyit"]}"><th scope="row">{un["beuyit"]}</th><td>p. {un["calligraphie_page"]}, l. {un["calligraphie_ligne"]} '
        f'et {deux["calligraphie_ligne"]}</td><td>p. {un["imprime_page"]}, l. {un["imprime_ligne"]}</td></tr>'
        for un, deux in zip(vers[::2], vers[1::2]))
    contenu = (f'<h1>Comparer les deux écritures</h1><p>{html.escape(fiche["titre"])}, {fiche["beuyits"]} beuyits. '
               f'La place de chaque vers dans les deux PDF.</p><p class="alerte">{RESERVE}</p>'
               f"<table><thead><tr><th>Beuyit</th><th>Calligraphie</th><th>Imprimé</th></tr></thead><tbody>{rangees}</tbody></table>")
    return {"nom": "comparer", "titre": "Comparer les deux écritures", "contenu": contenu, "sections": [], "meta": {}}


def image_locale(trouve):
    """<!-- image nom : description --> devient l'image du PDF si elle a été fabriquée ici."""
    nom, description = trouve.groups()
    if (SITE / "images" / nom).exists():
        return f'<img alt="{html.escape(description)}" src="images/{nom}">'
    return "–"


def page_comparer():
    dossier = RACINE / "donnees" / KHASSIDA
    fiche = json.loads((dossier / "khassida.json").read_text())
    vers = list(csv.DictReader(open(dossier / "correspondance.csv")))
    if not (SITE / "vignettes" / KHASSIDA).exists() or not (dossier / "imprime.txt").exists():
        return page_comparer_sans_images(fiche, vers)
    texte = lire_texte(dossier)
    notes = {(v["beuyit"], v["hemistiche"]): "Un mot diffère entre les deux." for v in csv.DictReader(open(dossier / "variantes.csv"))}
    notes |= {(r["beuyit"], r["hemistiche"]): r["constat"] for r in csv.DictReader(open(dossier / "imprime-remarques.csv"))}

    premiers, blocs = {}, []
    for un, deux in zip(vers[::2], vers[1::2]):
        n = un["beuyit"]
        premiers.setdefault(un["calligraphie_page"], n)
        moities = ""
        for v, rang in ((un, "premier"), (deux, "second")):
            images = ""
            for suffixe, ecriture in (("c", "calligraphie"), ("i", "imprimé")):
                chemin = f"vignettes/{KHASSIDA}/{int(n):03d}-{v['hemistiche']}-{suffixe}.webp"
                l, h = Image.open(SITE / chemin).size
                images += (f'<img class="{suffixe}" src="{chemin}" width="{l}" height="{h}" loading="lazy" '
                           f'alt="Beuyit {n}, {rang} demi-vers, {ecriture}">')
            brouillon = f'<p class="arabe" lang="ar" dir="rtl">{texte[int(n), int(v["hemistiche"])]}</p>'
            note = notes.get((n, v["hemistiche"]))
            moities += f'<div>{images}{brouillon}{f"""<p class="note">{html.escape(note)}</p>""" if note else ""}</div>'
        blocs.append(
            f'<section class="beuyit" id="b{n}"><h3><a href="#b{n}">Beuyit {n}</a> <small>calligraphie p. {un["calligraphie_page"]}, '
            f'l. {un["calligraphie_ligne"]} et {deux["calligraphie_ligne"]} · imprimé p. {un["imprime_page"]}, '
            f'l. {un["imprime_ligne"]}</small></h3><div class="moities">{moities}</div></section>')

    acces = " ".join(f'<a href="#b{n}">{page}</a>' for page, n in premiers.items())
    contenu = (
        "<h1>Comparer les deux écritures</h1>"
        f'<p>{html.escape(fiche["titre"])}, {fiche["beuyits"]} beuyits. Pour chaque demi-vers : la calligraphie, '
        "l'imprimé, puis le texte numérique. Le premier demi-vers est à droite ; sur téléphone, il est en haut.</p>"
        '<p class="alerte"><b>Texte brouillon, non validé.</b> Il est décodé du PDF imprimé, pas de la calligraphie. '
        "Personne de compétent ne l'a encore relu : ne pas le copier ni le publier.</p>"
        f'<p class="acces"><b>Page de la calligraphie :</b> {acces}</p>' + "".join(blocs))
    return {"nom": "comparer", "titre": "Comparer les deux écritures", "contenu": contenu, "sections": [], "meta": {}}


def fabriquer(page, pages, lettres, signes):
    racine = "../" * page["nom"].count("/")
    contenu = page["contenu"]
    for marque, bloc in (("jalons", tableau_jalons(pages, racine)), ("pages", liste_pages(pages)), ("lettres", lettres), ("signes", signes)):
        contenu = contenu.replace(f"<!-- {marque} -->", bloc)
    contenu = re.sub(r"<!-- image (\S+) : (.*?) -->", image_locale, contenu)
    contenu = re.sub(r'href="(?!https?:)([^"#]+)\.md(#[^"]*)?"', r'href="\1.html\2"', contenu)
    contenu = re.sub(r"<table[^>]*>", r'<div class="defile">\g<0>', contenu).replace("</table>", "</table></div>")
    contenu = re.sub(r" (?=[»:;?%](?:\s|<|$))", "\u00a0", contenu).replace("« ", "«\u00a0")
    menu = ""
    for bloc, liens in MENU.items():
        menu += f"<h2>{bloc}</h2><ul>"
        for nom, texte in liens:
            ici = ' aria-current="page"' if nom == page["nom"] else ""
            menu += f'<li><a href="{racine}{nom}.html"{ici}>{texte}</a></li>'
        menu += "</ul>"
    sommaire = ""
    sections = page["sections"][0]["children"] if page["sections"] and page["sections"][0]["level"] == 1 else page["sections"]
    if len(sections) >= 3:
        liens = "".join(f'<li><a href="#{s["id"]}">{s["name"]}</a></li>' for s in sections)
        sommaire = f'<aside class="sommaire" aria-label="Sommaire"><b>Sommaire</b><ul>{liens}</ul></aside>'
    sortie = SITE / f'{page["nom"]}.html'
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(GABARIT.format(titre=page["titre"], nom=NOM, racine=racine, menu=menu, sommaire=sommaire, contenu=contenu))


def verifier_liens():
    """Chaque lien et chaque image du site doit mener quelque part."""
    casses = []
    for fichier in SITE.rglob("*.html"):
        texte = fichier.read_text()
        for cible in re.findall(r'(?:href|src)="([^"]+)"', texte):
            if cible.startswith("http"):
                continue
            chemin, _, ancre = cible.partition("#")
            vise = (fichier.parent / chemin).resolve() if chemin else fichier
            if not vise.exists() or (ancre and f'id="{ancre}"' not in vise.read_text()):
                casses.append(f"{fichier.relative_to(SITE)} -> {cible}")
    if casses:
        sys.exit("Liens cassés :\n" + "\n".join(casses))


def main():
    pages = [lire(f) for f in sorted(DOCS.rglob("*.md"), key=rang)] + [page_comparer()]
    for ancien in SITE.rglob("*.html"):
        ancien.unlink()
    lettres, signes = tableaux(KHASSIDA, SITE)
    for page in pages:
        fabriquer(page, pages, lettres, signes)
    shutil.copytree(DOCS / "images", SITE / "images", dirs_exist_ok=True)
    shutil.copytree(RACINE / "api", SITE / "api", dirs_exist_ok=True)
    shutil.copy(RACINE / "outils" / "style.css", SITE / "style.css")
    verifier_liens()
    print(f"{len(pages)} pages, liens contrôlés : {SITE / 'index.html'}")


if __name__ == "__main__":
    main()
