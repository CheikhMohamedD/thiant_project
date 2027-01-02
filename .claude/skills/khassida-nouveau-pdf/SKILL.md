---
name: khassida-nouveau-pdf
description: "Procédure pour faire lire un nouveau PDF de khassida au projet : reconnaître sa famille, écrire sa fiche, relier les vers, produire un brouillon, mesurer, documenter. Use when the user says « ajoute ce PDF », « nouvelle khassida », « est-ce qu'on sait lire ce PDF ? », « lis ce khassida », or drops a khassida PDF in sources/."
---

# khassida-nouveau-pdf

Un PDF à la fois. Lire d'abord `khassida-textes`.

## Étapes

1. **Ranger.** Le PDF va dans `sources/`, jamais dans Git. Noter d'où il vient et ce que l'on sait de ses droits.
2. **Reconnaître la famille**, avec `pdffonts` et `pdfimages -list` :

   | Ce que l'on voit | Famille | Chemin |
   |---|---|---|
   | Polices avec table Unicode (`uni yes`) | texte | `outils/texte_unicode.py`, puis contrôler devant l'image |
   | Polices sans table Unicode | composé | Une table des signes, comme `donnees/signes-xnsh14.csv` |
   | Aucune police, une image par page | photo | Relier à une copie composée, sinon lecture d'image |
   | Des photos d'un livret | livret | Coins du cadre dans la fiche, `outils/redresser.py`, puis comme une photo |

3. **Écrire la fiche** `donnees/<id>/khassida.json` : témoins, empreintes, premier et dernier vers. Voir `docs/metadonnees.md`. Tous les textes commencent à `ABSENT`.
4. **Relier** : `outils/correspondance.py <id>`. Il s'arrête si les nombres de vers diffèrent. Ne pas forcer : chercher le vers en trop ou le poème suivant.
5. **Produire le brouillon** dans la famille trouvée. Un signe inconnu donne `⟨?⟩`.
6. **Contrôler** : `outils/verifier.py <id> --image`, puis chaque désaccord devant l'image. Ajouter à la fiche `acrostiche` ou `metre` si le poème le permet. Comparer ensuite les deux copies demi-vers par demi-vers, et noter les différences dans `variantes.csv`.
7. **Mesurer et écrire** : une ligne dans `docs/lire-un-pdf.md`, un jalon depuis `docs/jalons/modele.md`, avec « Pas vérifié ».
8. **Police, si demandée** : noter les coupures et les lettres d'un beuyit dans `donnees/<id>/essais/decoupe-<n>.json`, puis `outils/police.py <id>`, qui réunit tous les beuyits découpés. `outils/formes.py` dit quel beuyit découper ensuite. Tout reste local. Voir les jalons J12 et J13.
9. **Finir** par `outils/controler.py`, puis une PR.

## Règles

- Un outil qui marche pour un seul PDF se généralise quand le deuxième arrive, pas avant.
- Une mesure se fait sur des vers que l'outil n'a pas servis à régler.
- Ne pas annoncer « le projet sait lire ce type de PDF » avec un seul exemple : écrire « 1 PDF sur 1 ».
