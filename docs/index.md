# Documents des khassidas

Ce projet transcrit les khassidas à partir de PDF calligraphiés, qui sont des images, et relie chaque ligne à son texte arabe. Le but : un texte vérifié, puis la calligraphie elle-même reconstruite en numérique, où chaque lettre porte sa lecture et son sens. Le tout ouvert à la recherche par une API.

## Où en est le projet

Deux khassidas, de 152 et 58 beuyits, sont reliées chacune entre une calligraphie et un imprimé. Leur texte existe en brouillon et attend d'être relu. Le détail est dans les [jalons](jalons/index.md).

## Ce que le texte doit garantir

- **Fidélité** : ce qui est écrit dans la calligraphie, sans correction ni modernisation.
- **Traçabilité** : chaque demi-vers renvoie à une page et une ligne du PDF.
- **Vérification** : rien n'est publié sans la lecture d'une personne compétente, nommée et datée.
- **Recherche** : une forme sans signes, calculée depuis le texte vérifié.
- **Stabilité** : une version publiée ne change plus. Une correction donne une nouvelle version.

## Voir aussi

- [Le projet](projet.md) : pourquoi, et avec quelle méthode
- [Comparer les deux écritures](comparer.md) : la première khassida, vers par vers
- [Comparer Tuhfatou](comparer-tuhfatou.md) : la deuxième, vers par vers
- [Tableau des caractères](caracteres.md) : chaque lettre au début, au milieu, à la fin et seule
- [Calligraphie numérique](calligraphie-numerique.md) : la page reconstruite, trait par trait
- [Écrire avec la calligraphie](ecrire.md) : taper au clavier dans l'écriture du livret, premier essai
- [Quels PDF sait-on lire ?](lire-un-pdf.md) : ce qui marche, et le chemin vers tous les autres
- [API ouverte](api.md) : lire les données depuis une application
- [Lettres et signes](lettres.md) : lire la calligraphie quand on connaît l'arabe imprimé
- [Lien avec Thiant](lien-thiant.md) : comment l'app recevra les textes
