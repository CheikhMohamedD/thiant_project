# Types de texte

Tanzil publie le même texte sous plusieurs formes, pour l'affichage ou pour la recherche. Le principe est repris ici : deux textes viennent des sources, les autres sont calculés.

## Les cinq types

| Type | Contenu | Origine | État |
|---|---|---|---|
| `calligraphie` | Ce que porte la page calligraphiée, avec tous ses signes | transcrit | pas commencé |
| `imprime` | Ce que porte le PDF imprimé | décodé du PDF | brouillon, [J2](jalons/J2-texte-de-l-imprime.md) |
| `maghribi` | Le type `calligraphie`, avec les lettres à points ouest-africains | calculé | pas commencé |
| `simple` | Le type `calligraphie`, sans signes de lecture | calculé | pas commencé |
| `recherche` | Le type `simple`, avec les formes de alif, hamza et ya réunies | calculé | pas commencé |

Le type `calligraphie` fait foi. Un type calculé n'est jamais corrigé à la main : on corrige le texte d'origine et on recalcule.

## La lettre et son dessin

Le fa calligraphié a son point en dessous, mais c'est un fa. Dans le type `calligraphie`, on écrit donc la lettre ordinaire, et une police lui donne son dessin.

Le type `maghribi` sert quand cette police manque. Il utilise les lettres Unicode qui portent déjà ces points :

| Lettre | Type `calligraphie` | Type `maghribi` |
|---|---|---|
| fa | ف `U+0641` | ڢ `U+06A2` |
| qaf | ق `U+0642` | ڧ `U+06A7` |

## Règles Unicode proposées

- Texte en UTF-8, forme NFC.
- Pas de lettres déjà mises en forme (`U+FB50` à `U+FEFF`) : la liaison est le travail de la police.
- L'allongement du trait (`U+0640`) n'est pas transcrit, sauf quand il porte seul une hamza : une fois, au beuyit 11.
- Alif, hamza et ta marbouta restent comme dans la source.

## À décider

Le brouillon garde partout la forme de la source. Le choix définitif peut se faire plus tard, par outil et sans perte.

- **Le ya final couché** : `U+06D2` garde sa forme, `U+064A` garde sa lettre. Les deux PDF l'emploient.
- **Le noun final sans point** : `U+06BA` garde sa forme, `U+0646` garde sa lettre. Dans l'imprimé, les 152 noun finals sont sans point.
- **La marque de fin de ligne** de la calligraphie : à identifier avant de la transcrire. Voir [Lettres et signes](lettres.md).
