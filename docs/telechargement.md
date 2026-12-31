# Téléchargement

Aucun texte n'est encore publié, parce qu'aucun n'est validé.

## Dans le dépôt

| Fichier | Contenu |
|---|---|
| `api/v1/` | Toutes les données publiées, en JSON : voir [API ouverte](api.md) |
| `donnees/wakana-haqqan/khassida.json` | Fiche de la khassida |
| `donnees/wakana-haqqan/correspondance.csv` | Place des 304 demi-vers dans les deux PDF |
| `donnees/wakana-haqqan/variantes.csv` | Différences relevées entre les PDF |
| `donnees/wakana-haqqan/imprime-remarques.csv` | Les points du texte à trancher |
| `donnees/tuhfatou/` | Les mêmes fichiers pour Tuhfatou, 116 demi-vers |
| `donnees/alphabet.csv` | Nom et son de chaque caractère |
| `donnees/signes-xnsh14.csv` | Les signes du PDF imprimé et la lettre de chacun |

## À refaire chez soi

Avec les PDF dans `sources/`, `outils/controler.py` écrit aussi :

| Fichier | Contenu |
|---|---|
| `donnees/wakana-haqqan/imprime.txt` | Texte de l'imprimé. **Brouillon, à ne pas publier** |
| `donnees/tuhfatou/imprime.txt` | Même chose pour Tuhfatou. **Brouillon, à ne pas publier** |
| `donnees/wakana-haqqan/imprime-lettres.csv` | Les 5 671 lettres : forme, signes, place dans la page |

## Prévu pour la version 1.0

Un fichier par [type de texte](types-de-texte.md), en UTF-8, une ligne par demi-vers :

```
wakana-haqqan|13|1|[texte validé]
wakana-haqqan|13|2|[texte validé]
```

## Avant de télécharger

Lire la page [Licence et sources](licence.md).
