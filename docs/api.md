# API ouverte

Les données du projet se lisent depuis n'importe quelle application, sans clé ni compte.

```bash
curl https://raw.githubusercontent.com/CheikhMohamedD/thiant_project/main/api/v1/khassidas.json
```

```json
{
 "khassidas": [
  {
   "id": "tuhfatou",
   "titre": "Tuhfatou",
   "titre_statut": "A_VALIDER",
   "beuyits": 58,
   "textes": { "calligraphie": "ABSENT", "imprime": "BROUILLON" },
   "adresse": "khassidas/tuhfatou.json"
  },
  {
   "id": "wakana-haqqan",
   "titre": "Wakaana haqan haleyna",
   "titre_statut": "A_VALIDER",
   "beuyits": 152,
   "textes": { "calligraphie": "ABSENT", "imprime": "BROUILLON" },
   "adresse": "khassidas/wakana-haqqan.json"
  }
 ]
}
```

## Ce qui répond aujourd'hui

Les adresses partent de `https://raw.githubusercontent.com/CheikhMohamedD/thiant_project/main/api/v1/`.

| Fichier | Réponse |
|---|---|
| `khassidas.json` | Les khassidas décrites, et le statut de leurs textes |
| `khassidas/{id}.json` | La fiche, puis chaque demi-vers : sa page et sa ligne dans chaque PDF, et son texte s'il est validé |
| `caracteres.json` | Chaque lettre et chaque signe : nom, son, remarque sur la calligraphie |

Le `sha256` d'une copie photographiée est l'empreinte de la liste des empreintes de ses photos, une par ligne, dans l'ordre des pages.

Aucun texte n'est encore validé : le champ `textes` de chaque demi-vers est donc vide.

## Lire un statut

`ABSENT`, `BROUILLON`, `A_VALIDER` ou `VALIDE` : voir [Vérification](verification.md). Une application ne montre comme sûr que ce qui est `VALIDE`. Cela vaut aussi pour le titre, avec `titre_statut`.

## Les règles

- **Un brouillon n'est jamais servi.** L'outil refuse aussi un texte `VALIDE` sans nom ni date.
- **Lecture seule.** Une correction passe par la relecture.
- **`main` bouge, une étiquette non.** Pour figer les données, remplacer `main` par une version publiée, quand il y en aura une.
- **Un champ de `v1` ne change pas de sens.** Il peut s'en ajouter. Une rupture donnerait `v2`.

Ce sont des fichiers, fabriqués par `outils/api.py` à partir de `donnees/`. Il n'y a ni base ni serveur à entretenir, et chacun peut en garder une copie.

## Ce qui viendra

| Demande | Attend |
|---|---|
| Le texte de chaque vers, dans chaque [type](types-de-texte.md) | la validation (J6) |
| Chaque lettre : forme, voyelle, place dans la page | la validation (J6) |
| Le tracé de la calligraphie | les droits sur le PDF : un tracé est une copie |
| Le sens de chaque mot | une traduction sourcée (J7) |
| La recherche d'un mot | un service à part, si l'usage le justifie |
