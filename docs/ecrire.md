# Écrire avec la calligraphie

Taper au clavier, et voir le texte apparaître dans l'écriture du livret. C'est un essai, fait avec les huit premiers beuyits de Tuhfatou. Ce qui a été mesuré est dans le [jalon J13](jalons/J13-huit-beuyits.md).

La photo, la police et la traduction ne sont pas publiées. Elles s'affichent sur un ordinateur qui a les sources.

<!-- essai tuhfatou -->

## Comment c'est fait

1. **Les couleurs.** Dans le livret, une lettre noire porte des signes rouges, et une lettre rouge des signes noirs. La couleur sépare donc déjà les lettres de leurs signes.
2. **Les coupures.** Dans un mot, les lettres se touchent. Un fichier dit où couper et quelle lettre est quel morceau. L'outil refuse de continuer si un trait d'encre n'a pas de propriétaire.
3. **Les contours.** Chaque morceau devient un dessin vectoriel. Rien n'est redessiné.
4. **La police.** Une lettre vue plusieurs fois garde un seul dessin : celui qui ressemble le plus aux autres. Chaque lettre attache la suivante à l'endroit exact où elle a été coupée. Le clavier envoie de l'arabe ordinaire : le même texte s'affiche aussi dans n'importe quelle autre police.

## La police de référence

[Scheherazade New](https://software.sil.org/scheherazade/), de SIL, sous licence libre OFL 1.1. Elle a toutes les lettres et tous les signes, et c'est la famille de l'imprimé. Deux autres polices libres de SIL, Ruwudu et Alkalami, viennent d'Afrique de l'Ouest et ressemblent davantage au livret.

## Refaire l'essai

Il faut les photos du livret, [potrace](https://potrace.sourceforge.net) et HarfBuzz (`brew install potrace harfbuzz`), et la police de référence :

```bash
curl -L --create-dirs -o sources/polices/ScheherazadeNew-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/scheherazadenew/ScheherazadeNew-Regular.ttf
```

```bash
.venv/bin/python outils/police.py tuhfatou
```

```bash
.venv/bin/python outils/site.py
```
