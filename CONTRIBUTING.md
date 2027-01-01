# Contribuer au code

Pour relire un texte ou retrouver une source, voir plutôt [docs/contribuer.md](docs/contribuer.md).

## Le parcours

1. Une tâche dans les [issues](https://github.com/CheikhMohamedD/thiant_project/issues), qui dit quand elle est finie.
2. Une branche : `feat/J<n>-<sujet>`, `fix/<sujet>` ou `docs/<sujet>`.
3. `.venv/bin/python outils/controler.py`. GitHub lance la même commande.
4. Une pull request vers `main`, avec ce qui a été mesuré et ce qui n'a pas été vérifié.
   `main` est protégée : rien n'y entre sans pull request, sans la vérification « Essais, API, site et dépôt » et sans relecture. La fusion se fait en « squash » : le titre de la pull request devient le commit.
5. À la fin d'un jalon, sa page dans `docs/jalons/`, depuis le [modèle](docs/jalons/modele.md).

Commits et pull requests en anglais, au format [Conventional Commits](https://www.conventionalcommits.org/fr) : `feat(J3): …`. Documentation en français.

## Ce qui n'entre pas dans le dépôt

- Un PDF, une page scannée, une image ou un tracé qui en vient.
- Un texte qui n'est pas `VALIDE`, même dans une issue. Une référence suffit : `wakana-haqqan:13:1`.
- Une clé ou une adresse personnelle.

`outils/depot.py` refuse ces trois cas quand il les reconnaît. Il ne reconnaît pas tout : relire son diff.

Un problème de sécurité se signale en privé, jamais dans une issue : voir [SECURITY.md](SECURITY.md).

## Avec une IA

Bienvenue, aux mêmes règles, écrites dans [CLAUDE.md](CLAUDE.md). La personne qui ouvre la pull request répond de ce qu'elle contient. Une IA peut proposer un brouillon et signaler un doute. Elle ne complète pas un vers, ne traduit pas et ne valide pas.
