# J11 : Tuhfatou, deuxième khassida

**État : fait, à relire** · 2026-12-31

Tuhfatou a maintenant ses 58 beuyits reliés entre un livret calligraphié et un PDF imprimé, et un texte en `BROUILLON`. Deux nouvelles sortes de sources se lisent : des photos de livret, et un PDF qui porte déjà son texte. On compare les deux dans [Comparer Tuhfatou](../comparer-tuhfatou.md), sur un ordinateur qui a les sources.

## Les sources

| | Calligraphie | Imprimé |
|---|---|---|
| Nature | 15 photos de téléphone d'un livret de 12 pages, encre noire et rouge | PDF de 7 pages, avec sa table Unicode |
| Vers | page 1, ligne 5, à page 12, ligne 10 | page 3, ligne 5, à page 7, ligne 4 |
| Lignes de vers | 116 | 58 |
| Beuyits | **58** | **58** |

La page 9 du livret a été photographiée deux fois : une seule photo sert.

## Ce qui a été fait

- `outils/redresser.py` remet chaque photo à plat. Il suit le filet noir qui encadre la page, courbe quand le papier l'est, et étire l'image pour le rendre droit. Il ne retouche pas l'écriture.
- `outils/correspondance.py` accepte maintenant des photos autant qu'un PDF.
- `outils/texte_unicode.py` lit l'imprimé signe par signe. L'écart entre deux lettres dit s'il s'agit du même mot, d'un nouveau mot ou de l'autre moitié du vers. Les trois écarts sont bien séparés : 0, 8 et plus de 24 points. Tout autre écart arrête l'outil.
- `outils/prosodie.py` contrôle la rime et le mètre. Ce poème n'a pas l'acrostiche du premier : il fallait une autre preuve.
- Les 116 demi-vers ont été comparés à l'œil, photo contre imprimé.

## Résultat mesuré

| Mesure | Résultat |
|---|---|
| Pages remises à plat | 12 sur 12, filet suivi à 1 pixel près |
| Demi-vers reliés | 116 sur 116 |
| Mots, lettres | 494 et 2 099 |
| Beuyits dont les deux moitiés riment | 58 sur 58 |
| Demi-vers qui suivent le mètre rajaz | 116 sur 116 |
| Lettres lues pareil par le lecteur d'images de macOS | 2 090 sur 2 094 |
| Dessins de voyelles dont le caractère est le bon | 18 sur 18 |
| Mots différents entre les deux copies | aucun vu, un mot écrit avec un alif de moins |
| Différences notées | 11, dont une trouvée après coup, au [J13](J13-huit-beuyits.md) |

macOS signale six endroits. Tous revus sur l'image : le texte y est juste.

## Les onze différences

Elles sont dans `donnees/tuhfatou/variantes.csv`, à trancher par une personne compétente.

| Constat | Vers |
|---|---|
| Alif absent de la calligraphie, présent dans l'imprimé. La comparaison à l'œil l'avait manqué, la découpe en lettres l'a trouvé | 2, second demi-vers |
| Soukoun dans la calligraphie, absent de l'imprimé | 21, 46 et 47, second demi-vers |
| Madda sur la dernière lettre, absente de l'imprimé | 18, 34 et 41, second demi-vers |
| Hamza dans une seule des deux copies | 30, second demi-vers ; 34, premier |
| Alif de plus à la fin du mot dans la calligraphie | 49, premier demi-vers |
| Deux voyelles sur la même lettre, expliquées par une note du livret | 28, premier demi-vers |

Ne sont pas comptées comme différences les habitudes d'écriture du livret : le fa et le qaf à la manière maghrébine, le noun final sans point, la petite lettre qui allonge un pronom, la madda devant une hamza, la chadda qui lie deux mots, le soukoun omis devant certaines lettres.

## Ce que valent les contrôles

Des fautes ont été mises exprès dans le texte, une par une, pour voir si le mètre les trouve :

| Faute | Trouvée |
|---|---|
| Un mot perdu | 492 fois sur 494 |
| Un tanwin oublié | 35 sur 35 |
| Une voyelle oubliée | 1 185 sur 1 298 |
| Deux mots voisins échangés | 303 sur 378 |
| Une lettre perdue | 1 451 sur 2 099 |
| Une chadda oubliée | 37 sur 129 |
| Une voyelle mise pour une autre | 18 sur 2 596 |
| Un soukoun oublié | 0 sur 293 |

Le mètre dit donc que rien d'important ne manque. **Il ne dit pas que chaque voyelle est la bonne.**

Un décalage d'un demi-vers se voit tout de suite : seules 2 rimes sur 57 tomberaient encore juste.

## Preuve

```bash
.venv/bin/python outils/controler.py
.venv/bin/python outils/verifier.py tuhfatou --image
```

La comparaison à l'œil a été faite par Claude, le 31 décembre 2026.

## Pas vérifié

- **Personne lisant couramment l'arabe n'a relu le texte**, ni les onze différences, ni le nom du mètre.
- Deux beuyits entiers échangés passeraient la rime et le mètre. Seule la comparaison à l'œil l'exclut.
- La liste des habitudes d'écriture, plus haut, est une lecture de Claude. Une personne compétente peut y voir de vraies différences.
- Les photos font 1 125 × 2 000 pixels. Les originaux du téléphone, ou une numérisation, seraient plus nets.
- L'imprimé finit par deux lignes de prose, absentes des photos du livret. Elles ne sont ni reliées ni transcrites, pas plus que les titres et les formules d'ouverture.
- Les droits : l'imprimé porte la mention « tous droits réservés ». Voir [Licence et sources](../licence.md).

## Suite

- Une personne compétente lit les 116 demi-vers et tranche les onze différences.
- Le texte de la calligraphie, signe par signe, avec celui du premier poème (J3).
- Dans ce livret, l'encre rouge et l'encre noire séparent souvent une lettre de ses voyelles. Cela peut aider à relier chaque lettre à son trait (J5).
- Essayer le mètre sur la première khassida : 262 demi-vers sur 304 le suivent déjà. Les 42 autres sont peut-être des endroits à relire, ou une limite de l'outil.
