# Le projet

Les khassidas circulent surtout en PDF. Les plus lus sont des pages calligraphiées puis photographiées : on peut les regarder, pas y chercher un mot, ni les agrandir proprement, ni les relier à une traduction.

Le but est de savoir [lire tous ces PDF](lire-un-pdf.md), un par un, et d'ouvrir le résultat à tous.

## Pourquoi un texte vérifié

Le [projet Tanzil](https://tanzil.net/docs/tanzil_project) a connu le même problème avec le Coran : des copies numériques nombreuses, avec des signes manquants et des fautes recopiées d'un site à l'autre. Sa réponse a été un texte de référence unique, contrôlé, avec des versions et une licence claire. Ce projet reprend cette démarche pour les khassidas.

## Ce qui est différent ici

- **Les sources sont des images.** Il n'y a pas de texte numérique de départ pour la calligraphie.
- **L'écriture est ouest-africaine.** Certaines lettres n'ont pas les points de l'arabe imprimé courant. Un outil de lecture automatique s'y trompe.
- **Les sources ne sont pas toujours identiques.** Un mot peut changer d'une copie à l'autre. Il faut le signaler, pas choisir à la place du lecteur.

## La méthode

1. **Relier.** Compter les vers dans les deux PDF et associer chaque ligne calligraphiée à la même ligne imprimée. Aucun texte n'est lu à cette étape. Voir [Correspondance](correspondance.md).
2. **Transcrire.** Obtenir le texte de l'imprimé, puis le corriger ligne à ligne en regardant la calligraphie. Voir [Transcrire](transcrire.md).
3. **Vérifier.** Contrôles automatiques, puis lecture par une personne compétente. Voir [Vérification](verification.md).
4. **Publier.** Une version numérotée, avec son empreinte et la liste des changements. Voir [Mises à jour](mises-a-jour.md).
5. **Reconstruire.** Tracer la calligraphie, relier chaque trait à sa lettre, puis au sens du mot. Voir [Calligraphie numérique](calligraphie-numerique.md).
6. **Ouvrir.** Donner accès à l'ensemble par une [API open source](api.md).

## Ce que le projet ne fait pas

- Écrire un vers de mémoire, ou compléter un mot illisible.
- Publier la sortie d'une lecture automatique comme un texte.
- Traduire ou translittérer de lui-même. Ces textes viendront de sources validées.
- Dessiner une lettre qui manque. Un trait reconstruit vient toujours de l'encre de la page.
