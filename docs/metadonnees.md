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
| `metre`, `metre_statut` | Le mètre du poème, s'il sert de contrôle avec la rime, et son statut |
| `temoins` | Les sources utilisées |

## Un témoin

Un témoin est une copie du texte : un PDF, ou les photos d'un livret.

| Champ | Sens |
|---|---|
| `fichier`, `sha256` | Le PDF et son empreinte, pour savoir si c'est bien le même |
| `pages`, `nature` | Nombre de pages, image ou texte |
| `premier_vers`, `dernier_vers` | Page et ligne de début et de fin |
| `y_min`, `y_max` | Limite, en part de la hauteur de la page, entre les vers et le reste, sur la première et la dernière page |
| `zone` | La même limite pour toutes les pages : ce qui est au-dessus ou au-dessous n'est pas un vers |
| `police` | Pour un PDF qui porte son texte : la police des vers |
| `dossier`, `photos` | Pour un livret, à la place de `fichier` et `sha256` : une photo par page, son empreinte, et les quatre coins de son cadre, à peu près |

## Désigner un vers

Une référence s'écrit `khassida:beuyit:demi-vers`. Par exemple `wakana-haqqan:13:1`.

## Khassidas décrites

| `id` | Titre | Beuyits | Texte |
|---|---|---|---|
| `wakana-haqqan` | Wakaana haqan haleyna, d'après le nom du fichier, à confirmer | 152 | imprimé : brouillon |
| `tuhfatou` | Tuhfatou, à confirmer | 58 | imprimé : brouillon |
