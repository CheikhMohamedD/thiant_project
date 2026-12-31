# J12 : Essai de police sur un beuyit

**État : essai fini, à relire** · 2026-12-31 · Suite : [J13, huit beuyits](J13-huit-beuyits.md)

Le premier beuyit de Tuhfatou se retape au clavier dans l'écriture du livret. Ses lettres ont été vectorisées, séparées et rangées dans une grille face à une police arabe libre. La page est [Écrire avec la calligraphie](../ecrire.md).

## Ce qui a été fait

- `outils/encre.py` sépare l'encre noire de l'encre rouge et suit le contour de chaque morceau.
- `outils/decouper.py` coupe les mots en lettres, à l'endroit noté dans un fichier de découpe.
- `outils/police.py` fabrique la police, les deux couleurs comprises, puis retape chaque mot et le compare à la photo.
- `outils/formes.py` dit quelles formes un texte demande, et lesquelles manquent encore.
- `outils/translitterer.py` écrit un vers en lettres latines, règle par règle.
- `outils/essai.py` fait la page : la preuve, le clavier, la grille et la lecture.

## Résultat mesuré

| Mesure | Résultat |
|---|---|
| Encre de la photo couverte par les contours | 98,7 % |
| Traits d'encre sans propriétaire | aucun |
| Lettres découpées, comparées au texte imprimé | les mêmes, dans le même ordre |
| Formes de lettres tirées du beuyit | 20, et 8 signes sur 14 |
| Formes composées d'une lettre et d'un point | 6 |
| Mot retapé, encre commune avec la photo | 79 % en moyenne, de 66 à 94 % |
| Le même mot écrit deux fois par le copiste | 77 % d'encre commune |

Les deux dernières lignes se lisent ensemble : la police est aussi proche de la photo que le copiste l'est de lui-même.

Une forme composée a pu être comparée à une vraie : le noun de début, assemblé ici, partage 71 à 79 % de son encre avec celui du beuyit 2, selon l'endroit où l'on coupe. C'est autant que deux ba du copiste entre eux.

## Jusqu'où va un seul beuyit

| Texte | Lettres déjà écrites | Mots entiers |
|---|---|---|
| Tuhfatou, 2 099 lettres | 49 %, 53 % avec les formes composées | 44 sur 494 |
| Wakana Haqqan, 5 671 lettres | 46 %, 50 % avec les formes composées | 95 sur 1 281 |

Le reste vient vite, si l'on choisit bien les beuyits suivants :

| Beuyit ajouté | Lettres de Tuhfatou écrites |
|---|---|
| 42 | 77 % |
| 37 | 86 % |
| 18 | 91 % |
| 47 | 93 % |
| 56 | 95 % |

Les 98 formes du poème demandent 26 beuyits de plus. Elles écriraient ensuite 94 % des lettres de Wakana Haqqan. Presque tout ce qui manquerait est le noun et le ya de fin de mot, que l'imprimé de ce poème code autrement.

## Ce que cela permet, et ce que cela ne permet pas

- **Taper** un texte que l'on sait lire, et l'obtenir dans cette écriture : oui.
- **Lire** un khassida jamais transcrit : non, pas encore. La police va du clavier vers l'image. Mais chaque lettre découpée est aussi un modèle pour le chemin inverse, le [J10](index.md).
- **Imiter une autre main** : non. Chaque copiste demande sa propre découpe.

## Preuve

La commande réunit maintenant tous les beuyits découpés. Les chiffres de cette page sont ceux du premier beuyit seul, au moment de l'essai.

```bash
.venv/bin/python outils/police.py tuhfatou
```

```bash
.venv/bin/python outils/controler.py
```

## Pas vérifié

- **La traduction et la translittération.** Aucune source, aucune relecture : un essai de Claude, demandé par le responsable du projet, gardé hors du dépôt.
- La découpe et le nom de chaque morceau ont été posés par Claude. Une personne qui connaît cette écriture doit les relire.
- Le sens du point rouge sur le premier alif. Il est lu comme une marque de liaison.
- Les mots à écrire en rouge. Un seul se trouve dans ce beuyit.
- Le lam et l'alif croisés, vus au beuyit 18, ne sont pas dans la police.
- La police n'a été essayée que dans HarfBuzz et dans un navigateur, pas dans un traitement de texte.
- Sur GitHub, l'essai de la police est sauté : potrace n'y est pas installé.

## Suite

- Les beuyits 2 à 8 sont faits, dans l'ordre du poème : [J13](J13-huit-beuyits.md). La liste ci-dessus partait d'un seul beuyit, elle a été recalculée.
- Demander les droits avant toute diffusion de la police. Voir [Licence et sources](../licence.md).
