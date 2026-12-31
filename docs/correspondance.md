# Correspondance

La première khassida existe en deux PDF : une calligraphie en images et une version imprimée. La correspondance dit, pour chaque demi-vers, où il se trouve dans l'un et dans l'autre.

## Le principe

La calligraphie écrit un demi-vers par ligne. L'imprimé écrit le vers entier sur une ligne, en deux colonnes. Un beuyit occupe donc deux lignes d'un côté et une de l'autre.

| | Calligraphie | Imprimé |
|---|---|---|
| Premier vers | page 2, ligne 8 | page 1, ligne 10 |
| Dernier vers | page 32, lignes 9 et 10 | page 10, ligne 16 |
| Lignes de vers | 304 | 152 |
| Beuyits | **152** | **152** |

Les deux nombres sont égaux. Le beuyit numéro *n* est donc aux lignes 2*n* − 1 et 2*n* de la calligraphie, et à la ligne *n* de l'imprimé.

## Ce que contient l'imprimé en plus

Le PDF imprimé a 23 pages, mais cette khassida s'arrête à la page 10. Un autre poème commence à la page 11, et le texte continue jusqu'à la page 22. Rien de cela n'est dans la calligraphie.

## Le fichier

`donnees/wakana-haqqan/correspondance.csv` contient une ligne par demi-vers :

| Colonne | Sens |
|---|---|
| `beuyit` | 1 à 152 |
| `hemistiche` | 1 ou 2 |
| `calligraphie_page`, `calligraphie_ligne` | Place dans le PDF calligraphié |
| `imprime_page`, `imprime_ligne` | Place dans le PDF imprimé |
| `imprime_cote` | `droite` pour le premier demi-vers, `gauche` pour le second |

Les lignes se comptent depuis le haut de la page, titre et prière compris.

## La refaire

```bash
.venv/bin/python outils/correspondance.py wakana-haqqan
```

L'outil contrôle l'empreinte des PDF, compte les lignes et découpe les images. Il s'arrête si un nombre ne tombe pas juste.

## Limite

Un compte égal ne prouve pas que chaque vers est à sa place : deux vers échangés dans une même page passeraient. Le contrôle fait et celui qui reste sont dans le [jalon J1](jalons/J1-correspondance-des-lignes.md).

## Voir aussi

- [Comparer les deux écritures](comparer.md)
