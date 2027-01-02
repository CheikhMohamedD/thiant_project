# ThiAnt Project

Lire tous les PDF de khassidas, et en faire un texte arabe vérifié, relié à sa source, ouvert à tous.

*Open source tools and documentation to turn calligraphed khassida PDFs into verified Arabic text, linked line by line to its source. The documentation is in French.*

Les khassidas circulent surtout en images : on ne peut ni y chercher un mot, ni les relier à une traduction. Ce projet lit la page, relie chaque vers à sa place, puis fait vérifier le texte par une personne compétente. Son organisation suit [celle de Tanzil](https://tanzil.net/docs/home) pour le Coran.

## Où en est le projet

| | État |
|---|---|
| `wakana-haqqan` | 152 beuyits reliés entre un PDF calligraphié et un PDF imprimé |
| `tuhfatou` | 58 beuyits reliés entre les photos d'un livret calligraphié et un PDF imprimé |
| Leur texte | tiré de l'imprimé, en **brouillon**. Personne de compétent ne l'a relu, il n'est donc pas publié |
| Les autres PDF | voir [Quels PDF sait-on lire ?](docs/lire-un-pdf.md) |

La suite est dans les [jalons](docs/jalons/index.md) et les [tâches](https://github.com/CheikhMohamedD/thiant_project/issues).

## Commencer

Il faut Python 3.15, la version utilisée ici.

```bash
git clone https://github.com/CheikhMohamedD/thiant_project.git && cd thiant_project
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python outils/controler.py
open site/index.html
```

`controler.py` lance les essais, vérifie l'API et fabrique le site de la documentation.

Les PDF et les photos ne sont pas fournis, car leurs droits ne sont pas établis. Avec les mêmes fichiers dans `sources/`, et Poppler installé (`brew install poppler potrace harfbuzz`), la commande refait aussi le texte, les images et leurs contrôles.

## Lire les données depuis une application

```bash
curl https://raw.githubusercontent.com/CheikhMohamedD/thiant_project/main/api/v1/khassidas.json
```

Sans clé ni compte. Voir [API ouverte](docs/api.md).

## Dossiers

| Dossier | Contenu |
|---|---|
| `docs/` | La documentation, et un fichier par jalon |
| `donnees/` | Fiches, places des vers, alphabet, table des signes |
| `api/v1/` | L'API ouverte, fabriquée par `outils/api.py` |
| `outils/` | Un outil par étape, décrit en tête de chaque fichier |
| `essais/` | Les essais des règles de publication |

## Aider

Le plus utile est de **lire et valider**, ou de **retrouver l'origine d'un PDF**. Voir [Contribuer](docs/contribuer.md) ; pour le code, [CONTRIBUTING.md](CONTRIBUTING.md).

Le projet est maintenu avec l'aide d'une IA. Elle écrit des outils et prépare des brouillons. Elle ne valide jamais un texte.

## Licence

[MIT](LICENSE) pour le code et la documentation. Elle ne couvre ni les PDF, ni les textes : voir [Licence et sources](docs/licence.md).
