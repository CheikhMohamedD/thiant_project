---
titre: J8 : API ouverte
statut: commencé
date: 2026-12-31
resume: Dépôt public, trois adresses lisibles sans clé. Aucun texte servi, car aucun n'est validé.
---

# J8 : API ouverte

Une application peut déjà lire la liste des khassidas, la place de chaque vers et l'alphabet. Le texte s'ajoutera de lui-même le jour où il sera validé.

## Ce qui a été fait

- Le dépôt est public, sous licence MIT.
- `outils/api.py` écrit l'[API ouverte](../api.md) à partir de `donnees/`.
- `outils/thiant.py` appelle [Thiant](../lien-thiant.md), avec une clé réglée hors de Git.
- `outils/depot.py` refuse un PDF, une image qui en vient, un texte non validé ou une clé.
- `outils/controler.py` lance tout. GitHub fait de même à chaque proposition.

## Preuve

```bash
.venv/bin/python outils/controler.py
```

Neuf essais, avec des données fictives : un texte non validé ne sort pas, un texte validé sort avec le nom et la date, un texte `VALIDE` sans nom est refusé, une clé ne part ni en clair ni vers un autre site.

## Pas vérifié

- Aucune application ne lit encore cette API.
- Thiant ne délivre pas encore de clé : l'appel n'a été essayé que sur sa route publique, et avec une clé fictive sur un faux serveur.
- `depot.py` reconnaît des cas connus. Il ne remplace pas une relecture.

## Suite

- Côté Thiant : créer une clé, lire l'API ouverte.
- Servir le texte, après le J6.
