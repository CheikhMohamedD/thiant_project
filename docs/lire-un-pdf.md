# Quels PDF sait-on lire ?

Le but est de lire tous les PDF de khassidas. Cette page dit ce qui marche aujourd'hui, par famille de PDF, et ce qu'il manque.

## Reconnaître la famille

```bash
pdffonts fichier.pdf
pdfimages -list fichier.pdf
```

| Ce que l'on voit | Famille | Sait-on la lire ? |
|---|---|---|
| Des polices, avec `uni yes` | Texte | **Oui, 1 PDF sur 1.** Le texte se lit signe par signe, puis se contrôle devant l'image |
| Des polices, avec `uni no` | Composé sans table | **Oui, 1 PDF sur 1.** Chaque nouvelle police demande sa table des signes |
| Une image par page, et une copie composée du même poème existe | Photo avec copie | **En partie.** Les vers sont reliés, 2 sources sur 2 : un PDF d'images et des photos de livret. Le texte reste à corriger devant l'image |
| Une image par page, sans copie | Photo seule | **Non.** Le dernier essai lisait mal 55,9 % des caractères |

Le détail des essais est dans les jalons [J0](jalons/J0-etat-des-lieux.md), [J1](jalons/J1-correspondance-des-lignes.md), [J2](jalons/J2-texte-de-l-imprime.md) et [J11](jalons/J11-tuhfatou.md).

## Photographier un livret

Des photos de téléphone suffisent si le **cadre imprimé autour de la page** est entier : c'est lui que l'outil suit pour remettre la page à plat. Une page par photo, sans doigt sur le cadre, avec l'image d'origine plutôt qu'une copie passée par une messagerie, qui la réduit.

## Le chemin vers la photo seule

C'est la famille la plus difficile. Un outil de lecture générale échoue parce qu'il n'a jamais appris cette écriture. Il faut des exemples sûrs :

1. corriger un premier texte devant sa calligraphie (J3) ;
2. relier chaque lettre à son trait (J5). Cette khassida donnerait plus de 5 000 lettres dont on connaît le dessin ;
3. entraîner une lecture sur ces exemples (J10) ;
4. la mesurer sur un PDF **qu'elle n'a jamais vu**, d'une autre main si possible ;
5. recommencer avec chaque PDF relu, qui donne de nouveaux exemples.

Même très bonne, cette lecture donnera un brouillon. Une personne compétente valide, comme pour les autres familles : voir [Vérification](verification.md).

## Ce qui aide le plus

- Des PDF **composés** du même poème qu'une calligraphie : ils donnent le texte de départ.
- Des **images plus nettes**. Celles d'aujourd'hui ont 94 pixels de haut par vers.
- Une personne qui lit cette écriture.

Pour proposer un PDF, ouvrir une [tâche sur GitHub](https://github.com/CheikhMohamedD/thiant_project/issues/new?template=pdf.yml), sans joindre le fichier.
