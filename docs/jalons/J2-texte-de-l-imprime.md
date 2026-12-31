---
titre: J2 : Texte de l'imprimé
statut: fait, à relire
date: 2026-12-31
resume: 304 demi-vers en brouillon, 5 671 lettres identifiées avec leur position, sans lecture automatique.
---

# J2 : Texte de l'imprimé

La khassida existe maintenant en texte Unicode. Elle est en `BROUILLON` : personne de compétent ne l'a relue. On la lit sous les images, dans [Comparer](../comparer.md), sur un ordinateur qui a les PDF. Le brouillon n'est pas publié.

## Ce qui a été fait

- Le PDF imprimé ne contient pas de texte, mais il contient ses signes : corps des lettres, points et voyelles, chacun avec sa place. Les 112 signes ont été identifiés un par un, dans `donnees/signes-xnsh14.csv`.
- `outils/texte_imprime.py` les assemble en lettres, puis en mots, et écrit `imprime.txt`.
- Il écrit aussi `imprime-lettres.csv` : une ligne par lettre, avec sa forme (début, milieu, fin, seule), ses voyelles et sa place sur la page. Le [tableau des caractères](../caracteres.md) en est tiré.
- `outils/verifier.py` contrôle le résultat.

## Résultat mesuré

| Mesure | Résultat |
|---|---|
| Demi-vers | 304 sur 304 |
| Mots, lettres | 1 281 et 5 671 |
| Signes inconnus ou illisibles | 0 |
| Lettres dont la forme dessinée correspond à leur place dans le mot | 5 671 sur 5 671 |
| Beuyits dont la première lettre suit l'acrostiche | 152 sur 152 |
| Lettres lues pareil par le lecteur d'images de macOS | 5 301 sur 5 652 |

La dernière ligne compare le texte à une seconde lecture, faite sur l'image et sans lien avec le décodage. Sur les 351 lettres restantes, 307 sont un noun sans point ou un ya couché, que cet outil ne connaît pas. Les autres forment 43 endroits, tous revus sur l'image : le décodage y est juste.

## L'acrostiche

Les premières lettres des 152 beuyits forment six phrases qui se suivent sans trou. Elles correspondent à trois passages du Coran, retrouvés dans le texte du Complexe du roi Fahd (numéros de la lecture Hafs) :

| Beuyits | Passage |
|---|---|
| 1 à 26, 27 à 50, 51 à 74 | 30:47, la phrase placée en titre, trois fois |
| 75 à 89, 90 à 104 | 3:195, le début, deux fois |
| 105 à 152 | 32:17, du début à la fin |

Une seule différence avec l'écriture du Coran, hamza mise à part : le mot « قرة » y prend cinq lettres, ق ر ر ه ت.

Un vers oublié, ajouté ou déplacé casserait la suite. C'est la meilleure preuve que l'ordre du [jalon J1](J1-correspondance-des-lignes.md) est juste.

## Preuve

```bash
.venv/bin/python outils/texte_imprime.py
.venv/bin/python outils/verifier.py --image
```

Les contrôles ont été essayés avec quatre fautes volontaires : une lettre changée, un vers supprimé, un signe illisible, deux vers échangés. Les quatre ont été refusées.

Claude a comparé à l'œil 96 demi-vers avec leur image, le 31 décembre 2026 : ceux où les deux lectures différaient le plus.

## À trancher

| Vers | Constat |
|---|---|
| 31, premier demi-vers | Un tiret barre l'alif dans l'imprimé. La calligraphie met un point au même endroit, et une damma au-dessus. Le tiret n'est pas transcrit |
| 45, premier demi-vers | Un espace presque invisible entre deux mots. Lu comme deux mots |
| 126, second demi-vers | Deux étoiles encadrent le dernier mot. Elles ne sont pas transcrites |

## Pas vérifié

- Personne lisant couramment l'arabe n'a relu le texte.
- Les 208 autres demi-vers ont passé les contrôles, mais n'ont pas été comparés à l'œil.
- Après une lettre qui ne s'attache pas (alif, dal, ra, waw), l'imprimé colle souvent deux mots. Le texte garde ces mots collés.
- L'imprimé ne note que 9 soukouns. La calligraphie en porte bien plus : ils viendront au J3.
- Le reste du PDF imprimé, après la page 10, n'a pas été décodé.

## Suite

J3, le texte de la calligraphie. Voir la [feuille de route](index.md).
