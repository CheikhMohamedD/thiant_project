"""Le tableau des caractères : chaque lettre à chaque place du mot, vue dans l'imprimé.

Appelé par site.py. Les exemples viennent de imprime-lettres.csv, aucun n'est choisi à la main.
Sans le PDF, les tableaux gardent le nom et le son de chaque caractère, sans exemple.
"""
import csv
import html
from collections import defaultdict

from PIL import Image, ImageChops

from correspondance import DPI, RACINE

FORMES = {"debut": "Début", "milieu": "Milieu", "fin": "Fin", "seul": "Seul"}
PIXELS_PAR_POINT = DPI / 72
TEINTE = (196, 228, 214)


def lire_lettres(dossier):
    """Les lettres, chacune avec le mot (la liste de ses lettres) où elle se trouve."""
    mots = defaultdict(list)
    for l in csv.DictReader(open(dossier / "imprime-lettres.csv")):
        for champ in ("x", "y", "largeur"):
            l[champ] = float(l[champ])
        mots[l["beuyit"], l["hemistiche"], l["mot"]].append(l)
    return [(l, mot) for mot in mots.values() for l in mot]


def exemple(cas):
    """Le mot le plus court d'au moins deux lettres, loin du pied de page, le premier dans le texte à longueur égale."""
    return min(cas, key=lambda c: (c[0]["y"] < 110, len(c[1]) < 2, len(c[1]), int(c[0]["beuyit"]), int(c[0]["hemistiche"])))


def decouper(lettre, mot, pages, chemin):
    """Le mot dans la page imprimée, la lettre montrée sur fond teinté."""
    page = int(lettre["imprime_page"])
    if page not in pages:
        pages[page] = Image.open(RACINE / ".pages" / chemin.parent.parent.name / "imprime" / f"{page:02d}.png").convert("RGB")
    image = pages[page]
    gauche = min(l["x"] for l in mot) - 2.5
    droite = max(l["x"] + l["largeur"] for l in mot) + 2.5
    base = image.height / PIXELS_PAR_POINT - lettre["y"]
    haut, bas = base - 27, base + 17
    p = PIXELS_PAR_POINT
    zone = image.crop(tuple(round(v * p) for v in (gauche, haut, droite, bas)))
    fond = Image.new("RGB", zone.size, "white")
    fond.paste(TEINTE, (round((lettre["x"] - gauche) * p), 0, round((lettre["x"] + lettre["largeur"] - gauche) * p), zone.height))
    ImageChops.multiply(zone, fond).save(chemin, quality=80)
    return zone.size


def case(cas, nom, dossier_images, pages, legende):
    if not cas:
        return "<td>–</td>"
    lettre, mot = exemple(cas)
    chemin = dossier_images / f"{nom}.webp"
    l, h = decouper(lettre, mot, pages, chemin)
    b = lettre["beuyit"]
    return (f'<td><a href="comparer.html#b{b}"><img src="vignettes/{chemin.parent.parent.name}/caracteres/{chemin.name}" '
            f'width="{l}" height="{h}" loading="lazy" alt="{html.escape(legende)}, beuyit {b}"></a>'
            f'<small>{len(cas)} fois</small></td>')


def tableaux_sans_images():
    rangees = {"lettre": "", "signe": ""}
    for a in csv.DictReader(open(RACINE / "donnees" / "alphabet.csv")):
        c, code = a["caractere"], f"{ord(a['caractere']):04X}"
        porteur = "\u0640" if a["type"] == "signe" else ""
        rangees[a["type"]] += (f'<tr id="u{code}"><th scope="row"><span class="arabe" lang="ar" dir="rtl">{porteur}{c}</span><b>{a["nom"]}</b>'
                               f'<small>U+{code}</small></th><td>{html.escape(a["son"])}</td><td>{html.escape(a["calligraphie"]) or "–"}</td></tr>')
    entete = "<tr><th>Caractère</th><th>Se lit</th><th>Dans la calligraphie</th></tr>"
    return tuple(f'<table class="caracteres"><thead>{entete}</thead><tbody>{r}</tbody></table>' for r in rangees.values())


def tableaux(khassida, site):
    """Deux tableaux HTML : les lettres par position, puis les signes de lecture."""
    dossier = RACINE / "donnees" / khassida
    if not (dossier / "imprime-lettres.csv").exists() or not (RACINE / ".pages" / khassida / "imprime").exists():
        return tableaux_sans_images()
    lettres = lire_lettres(dossier)
    images = site / "vignettes" / khassida / "caracteres"
    images.mkdir(parents=True, exist_ok=True)
    pages, par_lettre, par_signe = {}, defaultdict(list), defaultdict(list)
    for l, mot in lettres:
        # ئ est un ya qui porte une hamza : il compte avec le ya.
        par_lettre["ي" if l["lettre"] == "ئ" else l["lettre"], l["forme"]].append((l, mot))
        for signe in l["signes"]:
            par_signe[signe].append((l, mot))

    alphabet = list(csv.DictReader(open(RACINE / "donnees" / "alphabet.csv")))
    connues = {a["caractere"] for a in alphabet}
    manquants = ({c for c, _ in par_lettre} | set(par_signe)) - connues - {"\u0640"}
    if manquants:
        raise SystemExit(f"Caractères absents de donnees/alphabet.csv : {manquants}")

    rangees = {"lettre": "", "signe": ""}
    for a in alphabet:
        c, code = a["caractere"], f"{ord(a['caractere']):04X}"
        porteur = "\u0640" if a["type"] == "signe" else ""
        debut = (f'<tr id="u{code}"><th scope="row"><span class="arabe" lang="ar" dir="rtl">{porteur}{c}</span>'
                 f'<b>{a["nom"]}</b><small>U+{code}</small>{html.escape(a["son"])}'
                 + (f'<small>Calligraphié : {html.escape(a["calligraphie"])}</small>' if a["calligraphie"] else "") + "</th>")
        if a["type"] == "lettre":
            cases = "".join(case(par_lettre[c, f], f"{code}-{f}", images, pages, f"{a['nom']}, {t.lower()}") for f, t in FORMES.items())
        else:
            cases = case(par_signe[c], code, images, pages, a["nom"])
        rangees[a["type"]] += f'{debut}{cases}</tr>'
    entete = "<tr><th>Caractère et son</th>{}</tr>"
    return tuple(f'<table class="caracteres"><thead>{entete.format(colonnes)}</thead><tbody>{rangees[t]}</tbody></table>'
                 for t, colonnes in (("lettre", "".join(f"<th>{t}</th>" for t in FORMES.values())), ("signe", "<th>Exemple</th>")))
