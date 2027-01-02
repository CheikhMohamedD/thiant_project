# J13 : Huit beuyits dans une police

**État : essai fini, à relire** · 2026-12-31

Les beuyits 1 à 8 de Tuhfatou se retapent au clavier dans l'écriture du livret, avec une seule police. Ces huit beuyits suffisent pour écrire 91 % des lettres du poème. La page est [Écrire avec la calligraphie](../ecrire.md).

## Ce qui a été fait

- Sept beuyits de plus découpés : chaque lettre, chaque point et chaque voyelle a son propriétaire.
- `outils/encre.py` compare l'encre au papier qui l'entoure. Un reflet sur la photo ne change plus une lettre noire en lettre rouge.
- `outils/police.py` réunit tous les beuyits. Une lettre vue vingt fois garde le dessin qui ressemble le plus aux autres.
- La police change de dessin selon le voisin, comme le copiste : un lam devant un ha, un ba devant un ya, une kasra penchée sous un waw.
- `outils/essai.py` montre les huit beuyits, avec la translittération, le mot à mot et la traduction d'essai de chacun.

## Résultat mesuré

| Mesure | Résultat |
|---|---|
| Encre de la photo couverte par les contours | 98,6 à 98,8 % selon le beuyit |
| Traits d'encre sans propriétaire | aucun |
| Lettres découpées, comparées au texte imprimé | les mêmes, sauf un mot noté dans `variantes.csv` |
| Formes de lettres tirées du livret | 63, et 11 signes sur 15 |
| Formes composées d'une lettre et d'un point | 9 |
| Une lettre de la photo et son dessin dans la police | 77 % d'encre commune, médiane de 203 lettres |
| Un mot retapé et sa photo | 61 % d'encre commune, médiane de 71 mots, de 30 à 92 % |
| Le même mot écrit deux fois par le copiste | 54 % d'encre commune, médiane de 11 paires |

Les deux dernières lignes se lisent ensemble. La police est au moins aussi proche de la photo que le copiste l'est de lui-même. Un écart de quelques pixels suffit à faire tomber ce chiffre : les lettres se ressemblent, mais ne tombent pas au même endroit.

Ces chiffres ne se comparent pas à ceux du [J12](J12-essai-de-police.md). Là, chaque mot était retapé avec ses propres lettres. Ici, la lettre vient souvent d'un autre beuyit.

## Ce que huit beuyits écrivent

| Texte | Lettres déjà écrites | Mots entiers |
|---|---|---|
| Tuhfatou, 2 099 lettres | 91 %, 93 % avec les formes composées | 328 sur 494, 364 avec les formes composées |
| Wakana Haqqan, 5 671 lettres | 86 %, 89 % avec les formes composées | 591 sur 1 281, 691 avec les formes composées |

Avec un seul beuyit, c'était 49 % et 46 %. Parmi les beuyits jamais découpés, 5 demi-vers de Tuhfatou et 8 de Wakana Haqqan s'écrivent déjà en entier, 14 et 21 avec les formes composées. Une forme comptée comme écrite a un dessin dans la police : cela ne dit pas que le mot sera beau.

Les beuyits à découper ensuite, choisis pour ce qu'ils débloquent :

| Beuyit ajouté | Lettres de Tuhfatou écrites |
|---|---|
| 13 | 95,1 % |
| 21 | 96,6 % |
| 47 | 97,5 % |
| 11 | 98,0 % |

Dix-sept beuyits de plus donneraient les 98 formes du poème.

## Ce que la découpe a appris

- Au beuyit 2, un mot n'a pas d'alif entre le waw et le lam. L'imprimé en a un. La comparaison à l'œil du [J11](J11-tuhfatou.md) l'avait manqué. C'est la onzième différence.
- Un petit mim est posé sur un noun devant un ba, aux beuyits 5 et 7. L'imprimé y met un soukoun.
- Le mim final des deux moitiés du beuyit 5 porte un soukoun à queue.
- La kasra se penche sous le waw, le ra et le lam final.
- Le ha final du nom de Dieu a un trait de plus après un alif et deux lam.

## Preuve

```bash
.venv/bin/python outils/police.py tuhfatou
```

```bash
.venv/bin/python outils/controler.py
```

## Pas vérifié

- **La traduction et la translittération des huit beuyits.** Aucune source, aucune relecture : un essai de Claude, demandé par le responsable du projet, gardé hors du dépôt.
- La découpe, le nom de chaque morceau et les habitudes d'écriture ci-dessus. Tout a été posé par Claude. Une personne qui connaît cette écriture doit les relire.
- Les formes composées sont des suppositions : le copiste les aurait peut-être dessinées autrement.
- Le livret agrandit un peu ses lettres d'une page à l'autre. La police n'en tient pas compte, et trois demi-vers retapés sont plus larges que la photo de 7 à 15 %.
- Les mots à écrire en rouge ne se devinent pas. Ils sont notés pour ces huit beuyits seulement.
- La police n'a été essayée que dans HarfBuzz et dans un navigateur, pas dans un traitement de texte.
- Sur GitHub, l'essai de la police est sauté : potrace n'y est pas installé.

## Suite

- Faire relire les huit beuyits par une personne qui lit cette écriture.
- Découper les beuyits 13, 21, 47 et 11.
- Demander les droits avant toute diffusion de la police. Voir [Licence et sources](../licence.md).
