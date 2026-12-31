# Lien avec Thiant

Thiant est l'app qui affichera les khassidas. Les deux projets restent séparés et se parlent dans les deux sens, par leurs API.

| Sens | Comment | État |
|---|---|---|
| Thiant lit ce projet | par l'[API ouverte](api.md), sans clé | les adresses répondent. Thiant ne les lit pas encore |
| Ce projet appelle Thiant | par l'API de Thiant, avec une clé | le client est prêt. Thiant ne délivre pas encore de clé |

## Thiant lit ce projet

Thiant prend `khassidas.json`, puis le fichier de chaque khassida. Il ne garde que ce qui est `VALIDE`. Aucun texte ne l'est pour l'instant.

## Ce projet appelle Thiant

1. Copier `.env.example` en `.env`.
2. Y mettre l'adresse de Thiant et la clé, soi-même. Git ignore ce fichier.
3. Vérifier :

```bash
.venv/bin/python outils/thiant.py
```

```
http://localhost:3121 répond : ok
Clé d'API : absente
```

La clé part dans l'en-tête `Authorization: Bearer`. L'outil refuse de l'envoyer sans HTTPS, sauf sur l'ordinateur lui-même, ou de suivre un renvoi vers un autre site. Il ne l'affiche jamais.

**Si une clé a été écrite dans une issue, un commit ou un message**, la retirer dans Thiant et en créer une autre. L'effacer ne suffit pas.

## À quoi servira la clé

Proposition : seulement à **annoncer** une nouvelle version. Thiant viendrait ensuite chercher le texte dans l'API ouverte et le contrôlerait lui-même. Une clé volée ne permettrait donc pas d'écrire un texte dans l'app.

## Les règles

- Aucun des deux ne lit la base de l'autre, ni ne recopie son code.
- Seul un texte `VALIDE` entre dans l'app.
- Les images des PDF ne partent pas.
