"""La page d'essai d'une khassida : la découpe et la lecture de chaque beuyit, le clavier, la grille des lettres.

Appelé par site.py. Avec un nom de khassida, écrit la même page en un seul fichier, polices comprises :

    .venv/bin/python outils/essai.py tuhfatou
"""
import base64
import csv
import html
import json
import re
import sys

from correspondance import RACINE, verifier_empreinte
from formes import ALLONGE, LETTRE, SANS_SUITE
from translitterer import A_LIRE, translitterer
from verifier import lire_texte

REFERENCE = RACINE / "sources" / "polices" / "ScheherazadeNew-Regular.ttf"  # SIL, licence OFL 1.1
EMPREINTE = "794bac8dc9e83d1d620bc471ea694f5f31d0965ce8006490a79dfc51a2d283b3"
COLONNES = {"seul": "Seul", "debut": "Début", "milieu": "Milieu", "fin": "Fin"}
LIANT = "\u200d"
ABSENT = "<p><i>La photo, la grille et le clavier s'affichent sur un ordinateur qui a les photos du livret.</i></p>"
TRAITS = {"ss01": "longues queues", "ss02": "autres fins"}
VARIANTES = [("ل", "debut", "devant un ha", f"لح{LIANT}", ""), ("م", "debut", "devant un ha", f"مح{LIANT}", ""), ("ب", "debut", "devant un ya", "بي", ""),
             *((c, "fin", "longue queue", f"{LIANT}{c}", "ss01") for c in "ىلي"), ("ب", "fin", "fin plate", f"{LIANT}ب", "ss02"), ("ي", "seul", "fin courte", "ي", "ss02")]
SCRIPT = """
(() => {
const E = JSON.parse(document.getElementById("essai-donnees").textContent), SANS = new Set(E.sansSuite), CONNUES = new Set(E.formes);
const saisie = document.getElementById("saisie"), rendu = document.getElementById("rendu"), manque = document.getElementById("manque");
const LETTRE = /[\\u0621-\\u063a\\u0641-\\u064a\\u0671\\u06ba\\u06d2]/, SIGNE = /[\\u064b-\\u0655\\u0670\\u06e5\\u06e6]/, Z = "\\u200d";
function formes(mot) {
  const l = [...mot.normalize("NFC")].filter(c => LETTRE.test(c) || c === "\\u0640"), s = []; let lie = false;
  l.forEach((c, i) => {
    const suite = i + 1 < l.length && c !== "\\u0621" && !SANS.has(c) && l[i + 1] !== "\\u0621", avant = lie && c !== "\\u0621";
    if (c !== "\\u0640") s.push([c, avant ? (suite ? "milieu" : "fin") : (suite ? "debut" : "seul")]);
    lie = suite;
  });
  return s;
}
function montrer() {
  const absents = new Map(); rendu.replaceChildren();
  for (const ligne of saisie.value.split("\\n")) {
    const p = document.createElement("p");
    for (const mot of ligne.split(/\\s+/).filter(Boolean)) {
      const trous = [...formes(mot).filter(([c, f]) => !CONNUES.has(c + " " + f)).map(([c, f]) => (/milieu|fin/.test(f) ? Z : "") + c + (/milieu|debut/.test(f) ? Z : "")),
                     ...[...mot].filter(c => SIGNE.test(c) && !E.signes.includes(c)).map(c => "\\u25cc" + c)];
      trous.forEach(t => absents.set(t, (absents.get(t) || 0) + 1));
      const nu = [...mot].filter(c => LETTRE.test(c)).join(""), des = trous.length ? undefined : E.rouges[nu];
      let rang = 0, coupe = [...mot].findIndex(c => LETTRE.test(c) && rang++ === des);
      if (coupe < 0) coupe = mot.length;
      [[mot.slice(0, coupe), ""], [mot.slice(coupe), " rouge"]].filter(([t]) => t).forEach(([t, c]) => {
        const s = document.createElement("span"); s.className = trous.length ? "arabe" : "calligraphie" + c; s.textContent = t; p.append(s);
      });
      p.append(" ");
    }
    rendu.append(p);
  }
  manque.textContent = "";
  if (absents.size) {
    manque.append("En gris, les mots que la police ne sait pas encore écrire. Il lui manque : ");
    [...absents.keys()].forEach(t => { const b = document.createElement("bdi"); b.className = "arabe"; b.textContent = t; manque.append(b, " "); });
  } else if (saisie.value.trim()) manque.textContent = "Tout est écrit avec les lettres du livret.";
}
saisie.oninput = montrer;
const traits = document.querySelectorAll("[data-trait]");
traits.forEach(t => t.onchange = () => { rendu.style.fontFeatureSettings = [...traits].filter(x => x.checked).map(x => `"${x.dataset.trait}"`).join(",") || "normal"; });
const feuilles = [...document.querySelectorAll(".un-beuyit")], onglets = document.querySelectorAll("[data-beuyit]");
function ouvrir(n) {
  feuilles.forEach(f => f.hidden = f.dataset.numero !== n);
  onglets.forEach(o => o.setAttribute("aria-pressed", o.dataset.beuyit === n));
}
onglets.forEach(o => o.onclick = () => ouvrir(o.dataset.beuyit));
ouvrir(onglets[0].dataset.beuyit);
document.querySelectorAll("#clavier button").forEach(b => b.onclick = () => {
  const a = saisie.selectionStart, z = saisie.selectionEnd, t = b.dataset.t;
  if (t === "effacer") saisie.setRangeText("", a === z ? Math.max(a - 1, 0) : a, z, "end"); else saisie.setRangeText(t, a, z, "end");
  montrer();
});
document.querySelectorAll("[data-texte]").forEach(b => b.onclick = () => { saisie.value = b.dataset.texte; montrer(); });
montrer();
})();
"""


def alphabet(sorte):
    return [a for a in csv.DictReader(open(RACINE / "donnees" / "alphabet.csv")) if a["type"] == sorte]


def montrer(lettre, forme):
    """La lettre sous une forme choisie : un caractère invisible simule ses voisines."""
    return LIANT * (forme in ("milieu", "fin")) + lettre + LIANT * (forme in ("milieu", "debut"))


def reglage(traits):
    return f' style="font-feature-settings:{",".join(repr(t) for t in traits)}"' if traits else ""


def mot_ecrit(mot):
    """Un mot avec ses deux encres : ce qui est noir, puis ce qui est rouge."""
    texte, places = mot["texte"], [i for i, c in enumerate(mot["texte"]) if LETTRE.match(c) or c == ALLONGE]
    coupe = len(texte) if mot["rouge_des"] is None else places[mot["rouge_des"]]
    return "".join(f'<span class="calligraphie{encre}"{reglage(mot["traits"])}>{t}</span>' for t, encre in ((texte[:coupe], ""), (texte[coupe:], " rouge")) if t)


def paire(texte, connu, trait=""):
    calligraphie = f'<span class="calligraphie" lang="ar" dir="rtl"{reglage([trait] if trait else [])}>{texte}</span>' if connu else '<span class="vide"></span>'
    return f'{calligraphie}<span class="arabe" lang="ar" dir="rtl">{texte}</span>'


def grille(formes):
    rangees = ""
    lettres = [(a["caractere"], a["nom"]) for a in alphabet("lettre") if a["caractere"] not in "ںے"]
    for c, nom in [lettres[0], ("أ", "alif, hamza dessus"), ("إ", "alif, hamza dessous"), ("آ", "alif, madda"), ("ٱ", "alif de liaison"), *lettres[1:]]:
        cases = ""
        for f in COLONNES:
            if (c in SANS_SUITE and f in ("debut", "milieu")) or (c == "ء" and f != "seul") or (c == "ٱ" and f == "fin"):
                cases += '<td class="sans"></td>'
                continue
            origine = formes.get(f"{c} {f}")
            etat = "manque" if not origine else f"tiré, vu {origine['vus']} fois" if origine["de"] == "livret" else "composé"
            cases += f'<td class="{etat.split(",")[0]}">{paire(montrer(c, f), origine)}<small>{etat}</small></td>'
        rangees += f'<tr><th scope="row"><b>{nom}</b><small>U+{ord(c):04X}</small></th>{cases}</tr>'
    for c, f, quoi, texte, trait in VARIANTES:
        rangees += (f'<tr><th scope="row"><b>{next(n for x, n in lettres if x == c)}</b><small>{quoi}</small></th>'
                    + "".join(f'<td class="tiré">{paire(texte, True, trait)}<small>variante</small></td>' if f == g else '<td class="sans"></td>' for g in COLONNES) + "</tr>")
    entete = "".join(f"<th>{t}</th>" for t in COLONNES.values())
    return f'<table class="grille"><thead><tr><th>Lettre</th>{entete}</tr></thead><tbody>{rangees}</tbody></table>'


def grille_signes(signes):
    rangees = ""
    for a in alphabet("signe"):
        c, vus = a["caractere"], signes.get(a["caractere"])
        texte = f"ه{c}" if c == "\u06e6" else f"ا{c}" if c in "\u0670\u0653" else f"د{c}"
        rangees += (f'<tr><th scope="row"><b>{a["nom"]}</b><small>U+{ord(c):04X}</small></th><td class="{"tiré" if vus else "manque"}">{paire(texte, vus)}'
                    f'<small>{f"tiré, vu {vus} fois" if vus else "manque"}</small></td></tr>')
    return f'<table class="grille signes"><thead><tr><th>Signe</th><th>Dessin</th></tr></thead><tbody>{rangees}</tbody></table>'


def clavier(essai):
    ecrites = {f.split()[0] for f in essai["formes"]}
    touches = ""
    for c in [*"ابتثجحخدذرزسشصضطظعغفقكلمنهوي", *"ىةءأإآؤئٱ"]:
        touches += f'<button type="button" data-t="{c}" class="{"" if c in ecrites else "pale"}">{c}</button>'
    signes = "".join(f'<button type="button" data-t="{a["caractere"]}" aria-label="{a["nom"]}" class="{"" if a["caractere"] in essai["signes"] else "pale"}">'
                     f'◌{a["caractere"]}</button>' for a in alphabet("signe"))
    autres = ('<button type="button" data-t="ـ" aria-label="trait d\'allongement">ـ</button><button type="button" data-t=" " class="large mot">espace</button>'
              '<button type="button" data-t="&#10;" class="mot">à la ligne</button><button type="button" data-t="effacer" class="mot">effacer</button>')
    return f'<div id="clavier" class="arabe" dir="rtl"><div>{touches}</div><div>{signes}{autres}</div></div>'


def lecture(khassida, beuyit):
    chemin = RACINE / "donnees" / khassida / "essais" / f"lecture-{beuyit:03d}.json"
    if not chemin.exists():
        return ""
    l, texte = json.loads(chemin.read_text()), lire_texte(chemin.parent.parent)
    vers = [texte[beuyit, n] for n in (1, 2)]
    if [m for m, _ in l["mots"]] != " ".join(vers).split():
        raise SystemExit(f"{chemin.name} ne suit plus le texte du beuyit")
    lignes = "".join(f'<tr><th scope="row">{nom}</th><td>{a}</td><td>{b}</td></tr>' for nom, (a, b) in (
        ("Translittération savante", [translitterer(v) for v in vers]), ("À lire en français", [translitterer(v, A_LIRE) for v in vers]),
        ("Traduction, essai", l["traduction"])))
    mots = "".join(f'<tr><td class="arabe" lang="ar" dir="rtl">{m}</td><td>{translitterer(m)}</td><td>{html.escape(sens)}</td></tr>' for m, sens in l["mots"])
    return (f'<h3>Lire et comprendre</h3><p class="alerte"><b>Essai de {html.escape(l["par"].split(",")[0])}, non validé.</b> '
            "La translittération suit des règles, la traduction n'a aucune source. Une personne compétente doit relire les deux avant tout usage.</p>"
            f'<table><thead><tr><th></th><th>Premier demi-vers</th><th>Second demi-vers</th></tr></thead><tbody>{lignes}</tbody></table>'
            f'<h4>Mot à mot</h4><table class="mots"><thead><tr><th>Arabe</th><th>Se lit</th><th>Sens proposé</th></tr></thead><tbody>{mots}</tbody></table>'
            f'<h4>À vérifier d\'abord</h4><ul>{"".join(f"<li>{html.escape(q)}</li>" for q in l["a_verifier"])}</ul>')


def feuille(khassida, ici, beuyit):
    n = beuyit["beuyit"]
    tailles = [min(12.5, 98 / large) if large else 12.5 for large in beuyit["largeurs"]]  # 12,5 : l'échelle de la photo
    preuves = "".join(
        f'<h3>{"Premier" if d == 1 else "Second"} demi-vers</h3><div class="preuve"><img src="{ici}/{n:03d}-{d}-photo.webp" alt="Photo du demi-vers"><small>la photo</small>'
        f'<img src="{ici}/{n:03d}-{d}-lettres.svg" alt="Le demi-vers, une couleur par lettre"><small>les contours, une couleur par lettre</small>'
        f'<p class="ligne" lang="ar" dir="rtl" style="font-size:{tailles[d - 1]:.2f}cqw">{" ".join(map(mot_ecrit, mots))}</p>'
        f'<small>retapé au clavier avec la police{", un peu réduit pour tenir dans la largeur" if tailles[d - 1] < 12.5 else ""}</small></div>'
        for d, mots in enumerate(beuyit["demi_vers"], 1))
    return f'<section class="un-beuyit" data-numero="{n}" aria-label="Beuyit {n}">{preuves}{lecture(khassida, n)}</section>'


def bloc(khassida):
    dossier = RACINE / "site" / "essais" / khassida
    if not (dossier / "essai.json").exists() or not REFERENCE.exists():
        return ABSENT
    verifier_empreinte(REFERENCE, EMPREINTE)
    (dossier / "reference.ttf").write_bytes(REFERENCE.read_bytes())
    essai, ici = json.loads((dossier / "essai.json").read_text()), f"essais/{dossier.name}"
    beuyits = essai["beuyits"]
    vers = {b["beuyit"]: "&#10;".join(" ".join(m["texte"] for m in d) for d in b["demi_vers"]) for b in beuyits}
    rouges = {"".join(LETTRE.findall(m["texte"])): m["rouge_des"] for b in beuyits for d in b["demi_vers"] for m in d if m["rouge_des"] is not None}
    donnees = {"formes": list(essai["formes"]), "signes": "".join(essai["signes"]), "sansSuite": "".join(sorted(SANS_SUITE)), "rouges": rouges}
    return (
        f"""<style>
@font-face {{ font-family: "Calligraphie"; src: url("{ici}/calligraphie.ttf"); }}
@font-face {{ font-family: "Scheherazade New"; src: url("{ici}/reference.ttf"); }}
@font-palette-values --rouge {{ font-family: "Calligraphie"; base-palette: 1; }}
</style>
<h2 id="beuyits">Beuyit par beuyit</h2>
<div class="acces-essai" role="group" aria-label="Choisir un beuyit">{"".join(f'<button type="button" data-beuyit="{n}" aria-label="Beuyit {n}">{n}</button>' for n in vers)}</div>
{"".join(feuille(khassida, ici, b) for b in beuyits)}
<h2 id="clavier-titre">Taper</h2>
<p>Au clavier de l'ordinateur ou avec les touches. Une touche pâle n'a encore aucun dessin du livret.</p>
<div class="acces-essai" role="group" aria-label="Remplir avec un beuyit">{"".join(f'<button type="button" data-texte="{v}" aria-label="Écrire le beuyit {n}">{n}</button>' for n, v in vers.items())}
<button type="button" data-texte="">Tout effacer</button>
{"".join(f'<label><input type="checkbox" data-trait="{t}"> {quoi}</label>' for t, quoi in TRAITS.items())}</div>
<textarea id="saisie" class="arabe" lang="ar" dir="rtl" rows="2" aria-label="Texte arabe à écrire">{next(iter(vers.values()))}</textarea>
{clavier(essai)}
<div id="rendu" lang="ar" dir="rtl" aria-live="polite"></div><p id="manque" class="note"></p>
<h2 id="grille">La grille des lettres</h2>
<p>Dans chaque case, le dessin du livret, puis en gris la même lettre dans Scheherazade New. <b>Tiré</b> : pris tel quel dans le livret. <b>Composé</b> : un corps et des points du livret, assemblés. <b>Manque</b> : à prendre dans un autre beuyit.</p>
{grille(essai["formes"])}
<h2 id="signes">Les signes</h2>{grille_signes(essai["signes"])}
<script type="application/json" id="essai-donnees">{json.dumps(donnees, ensure_ascii=False)}</script>
<script>{SCRIPT}</script>""")


def en_un_fichier(khassida):
    """La même page, sans rien d'autre à charger : pour un téléphone."""
    corps = bloc(khassida)
    types = {"ttf": "font/ttf", "webp": "image/webp", "svg": "image/svg+xml"}
    corps = re.sub(r"essais/[\w-]+/[\w-]+\.(ttf|webp|svg)", lambda m: f"data:{types[m[1]]};base64," + base64.b64encode((RACINE / "site" / m[0]).read_bytes()).decode(), corps)
    style = (RACINE / "outils" / "style.css").read_text()
    sortie = RACINE / "site" / "essais" / khassida / f"{khassida}-essai.html"
    sortie.write_text(f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                      f"<title>{khassida.capitalize()}, essai</title><style>{style}</style></head><body><main>"
                      f"<h1>{khassida.capitalize()} : écrire avec la calligraphie, essai</h1>{corps}</main></body></html>")
    return sortie


if __name__ == "__main__":
    print(en_un_fichier(sys.argv[1]).relative_to(RACINE))
