# Métadonnées

Chaque khassida a un dossier dans `donnees/`, avec sa fiche `khassida.json`.

## La fiche

| Champ | Sens |
|---|---|
| `id` | Nom court, sans accent, qui ne change jamais |
| `titre`, `titre_statut` | Titre usuel et son statut de validation |
| `titre_arabe` | Vide tant qu'il n'est pas validé |
| `beuyits`, `hemistiches_par_beuyit` | Nombre de vers et de demi-vers par vers |
| `textes` | Statut de chaque texte : `ABSENT`, `BROUILLON`, `A_VALIDER` ou `VALIDE` |
| `validations` | Pour chaque texte `VALIDE` : `par`, le nom de la personne, et `date` |
| `acrostiche`, `acrostiche_statut` | Les phrases formées par les premières lettres, et leur statut |
| `temoins` | Les PDF utilisés |

## Un témoin

Un témoin est une copie du texte, ici un PDF.

| Champ | Sens |
|---|---|
| `fichier`, `sha256` | Le PDF et son empreinte, pour savoir si c'est bien le même |
| `pages`, `nature` | Nombre de pages, image ou texte |
| `premier_vers`, `dernier_vers` | Page et ligne de début et de fin |
| `y_min`, `y_max` | Limite, en part de la hauteur de la page, entre les vers et le reste |

## Désigner un vers

Une référence s'écrit `khassida:beuyit:demi-vers`. Par exemple `wakana-haqqan:13:1`.

## Khassidas décrites

| `id` | Titre | Beuyits | Texte |
|---|---|---|---|
| `wakana-haqqan` | Wakaana haqan haleyna, d'après le nom du fichier, à confirmer | 152 | imprimé : brouillon |
