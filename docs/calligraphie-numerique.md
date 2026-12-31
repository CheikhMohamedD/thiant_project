# Calligraphie numérique

Le but final n'est pas seulement un texte. C'est la page calligraphiée elle-même, reconstruite en numérique : nette à toute taille, et où chaque lettre sait ce qu'elle est, comment elle se lit et ce que dit le mot.

## Un premier essai

Beuyit 31, premier demi-vers. En haut la photo, en bas le tracé. Ils n'apparaissent que sur le site fabriqué avec le PDF :

<!-- image trace-031-1-photo.webp : Photo du demi-vers calligraphié -->

<!-- image trace-031-1.svg : Le même demi-vers en contours vectoriels -->

Rien n'est dessiné à la main ni généré : le contour suit l'encre. Le tracé recouvre 98,8 % de l'encre détectée sur la photo agrandie. Pour le refaire, avec potrace installé :

```bash
.venv/bin/python outils/tracer.py wakana-haqqan 31 1
```

## Trois couches

| Couche | Ce qu'elle apporte | État |
|---|---|---|
| Le trait | Les contours de chaque lettre, point et voyelle, à leur place exacte | essai sur huit beuyits |
| Le caractère | Quelle lettre, quelle place dans le mot, quelle voyelle, comment elle se lit | fait pour l'imprimé, voir le [tableau](caracteres.md) |
| Le sens | Le mot, sa racine, sa traduction | attend une source validée |

Le lien entre les couches est la lettre. Le texte dit déjà quelles lettres attendre, dans quel ordre et sous quelle forme. Il reste à trouver chacune dans le trait calligraphié.

## La méthode

1. **Corriger** le texte devant la calligraphie, pour savoir exactement ce qu'elle porte.
2. **Tracer** les 304 demi-vers.
3. **Relier** chaque lettre du texte à son morceau de tracé. Dans un mot, les lettres se touchent : la coupure se propose par outil et se corrige à la main.
4. **Comparer** la page reconstruite à la photo, et publier l'écart mesuré.
5. **Tirer une police** des formes trouvées, pour écrire d'autres textes dans cette main. C'est une étape à part : une police imite, le tracé conserve.

L'essai complet, de la photo au clavier, existe pour huit beuyits : [Écrire avec la calligraphie](ecrire.md).

## La limite : la photo

Les pages font environ 720 pixels sur 990. Un demi-vers tient dans 94 pixels de haut. C'est assez pour lire, mais les bords fins de la plume sont déjà perdus dans l'image.

Le tracé peut être fidèle à cette photo, pas à l'encre d'origine. Une numérisation à 600 points par pouce changerait le résultat plus que tout réglage. Retrouver l'original fait donc partie du travail : voir [Contribuer](contribuer.md).

## Le sens

Une traduction ne s'écrit pas ici de mémoire et ne vient pas d'une traduction automatique. Chaque mot traduit aura sa source et le nom de la personne qui l'a validé. En attendant, l'emplacement reste vide. Seul l'[essai de police](jalons/J13-huit-beuyits.md) porte une traduction de travail, marquée non validée et gardée hors du dépôt.
