---
titre: J1 : Correspondance des lignes
statut: fait, à relire
date: 2026-12-31
resume: 152 beuyits des deux côtés, 304 demi-vers reliés sans lecture automatique.
---

# J1 : Correspondance des lignes

Chaque demi-vers de la calligraphie est relié au même demi-vers de l'imprimé. On peut les voir côte à côte dans [Comparer](../comparer.md).

## Ce qui a été fait

- Un outil qui compte les lignes des deux PDF et les associe : `outils/correspondance.py`.
- La table `correspondance.csv`, une ligne par demi-vers.
- Une page qui montre les 152 beuyits dans les deux écritures.

## Résultat mesuré

| Mesure | Résultat |
|---|---|
| Lignes de vers calligraphiées | 304, soit 152 beuyits |
| Lignes de vers imprimées | 152 |
| Premiers demi-vers de page comparés à l'œil, pages 3 à 32 | 30 sur 30 correspondent |
| Derniers demi-vers de page comparés à l'œil, pages 3 à 32 | 30 sur 30 correspondent |
| Différences de mot relevées | 1, au beuyit 6 |

Chaque page calligraphiée, de la 3 à la 32, commence et finit donc sur le bon vers, avec cinq beuyits entre les deux.

## Preuve

`outils/correspondance.py` s'arrête si les nombres diffèrent. La comparaison à l'œil a été faite par Claude, sur les images, le 31 décembre 2026.

## Pas vérifié

- Les 244 autres demi-vers n'ont pas été comparés un par un.
- La différence du beuyit 6 a été vue en passant. D'autres sont probables.
- Personne ne lisant couramment cette écriture n'a encore relu la page [Comparer](../comparer.md).

## Suite

[J2 : Texte de l'imprimé](J2-texte-de-l-imprime.md)
