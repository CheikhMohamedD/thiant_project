# ThiAnt Project, règles

But : savoir lire tous les PDF de khassidas, et publier un texte vérifié, relié à sa source, par une API ouverte. Feuille de route : [docs/jalons/index.md](docs/jalons/index.md). Ce que l'on sait lire aujourd'hui : [docs/lire-un-pdf.md](docs/lire-un-pdf.md).

## Règles non négociables

- **Rien de mémoire** : ni vers, ni mot, ni titre, ni traduction. Un texte vient d'un PDF ou d'une personne nommée. Illisible : `⟨?⟩`.
- **Rien n'est corrigé** : une différence se note, une personne tranche.
- **Une IA ne valide pas** : `VALIDE` demande un nom et une date.
- **Dépôt public** : ni PDF, ni image qui en vient, ni texte non validé, ni clé, ni donnée personnelle. Même règle pour les issues et les PR.
- **Thiant** est un projet privé à part. On lui parle par son API seulement, et rien de son code ou de ses documents n'est recopié ici.
- **Pas de « fini » sans mesure**. Un jalon dit aussi ce qui n'a pas été vérifié.

## Skills

| Domaine | Skill | Où |
|---|---|---|
| Tout texte de khassida | `khassida-textes` | `.claude/skills` |
| Lire un nouveau PDF | `khassida-nouveau-pdf` | `.claude/skills` |
| Texte des PR | `pr-description` | plugin privé `ceex-shared` |
| Méthode : cadrer, coder, prouver | `code-workflow`, `code-implement`, `code-verify`, `code-adr` | plugin privé `ceex-code-system` |
| Documentation | `documentation` | plugin `engineering` |

Les plugins privés s'activent dans `.claude/settings.local.json`, hors de Git. Sans eux, ce fichier et [CONTRIBUTING.md](CONTRIBUTING.md) suffisent.

## Code system

Ce tableau est le profil lu par les skills `code-*`.

| Clé | Valeur |
|---|---|
| Langue | français pour la documentation et les noms du métier ; anglais pour les commits et les PR |
| Specs | pas de dossier `specs/` : une issue cadre le travail, la page du jalon dans `docs/jalons/` en garde la preuve |
| Vérifier | `.venv/bin/python outils/controler.py` |
| Tests | `unittest`, dans `essais/`, avec des données fictives |
| Build | `.venv/bin/python outils/site.py` |
| Voir le site | `python3 -m http.server 3130 --bind 127.0.0.1 --directory site` |
| Largeurs à vérifier | 375 px et 1 440 px |
| API ouverte | `.venv/bin/python outils/api.py` après tout changement dans `donnees/` |
| Lien avec Thiant | `.venv/bin/python outils/thiant.py`, réglé par `.env` |
| Branches | `feat/J<n>-<sujet>`, `fix/<sujet>`, `docs/<sujet>` |
| Commits et PR | Conventional Commits en anglais ; PR avec `pr-description` ; aucune signature IA |
| Règles non négociables | section du même nom, en haut de ce fichier |

## Écrire la documentation

- Une page répond à une question. Commencer par la réponse.
- Phrases courtes, mots courants, un exemple ou une commande qui marche.
- Un lien plutôt qu'une copie. Un chiffre vient d'une commande citée.
- Une image de PDF s'écrit `<!-- image nom.png : description -->` : le site l'affiche si elle existe sur l'ordinateur.
