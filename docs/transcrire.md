# Transcrire

Règles pour passer de l'image au texte.

## Les règles

1. Écrire **ce que porte la calligraphie**, même si l'imprimé dit autre chose.
2. Une ligne de texte par demi-vers, désignée par son numéro de beuyit et de demi-vers.
3. Ne rien moderniser, ne rien compléter, ne rien corriger.
4. Mettre `⟨?⟩` à la place d'un signe ou d'un mot illisible.
5. Quand les deux PDF diffèrent, transcrire chacun tel quel et noter la différence.

## Noter une différence

Les différences vont dans `donnees/<khassida>/variantes.csv` : le beuyit, le demi-vers, la place du mot, le constat et son statut. On ne choisit pas la bonne version : c'est le rôle de la personne qui valide.

Première différence relevée, au beuyit 6, premier demi-vers, deuxième mot :

| Calligraphie | Imprimé |
|---|---|
| <!-- image variante-006-c.png : Deuxième mot du beuyit 6, calligraphié --> | <!-- image variante-006-i.png : Deuxième mot du beuyit 6, imprimé --> |

## D'où vient le texte

Le texte de départ est celui de l'imprimé, décodé au [jalon J2](jalons/J2-texte-de-l-imprime.md). Il sera corrigé demi-vers par demi-vers devant la calligraphie.

Trois chemins avaient été envisagés :

| Chemin | Ce que l'on sait |
|---|---|
| Demander le fichier source au copiste | L'imprimé a été composé avec ArabTeX. Un contact figure à la page 22 du PDF. Toujours utile, pour confirmer |
| **Décoder le PDF imprimé** | **Retenu.** Il contient 112 signes codés, sans table Unicode. La table a été faite à la main |
| Lecture automatique (OCR) | Mesurée dans `numerisation_khassida` : 27,4 % de caractères faux sur l'imprimé, 55,9 % sur la calligraphie, signes de lecture non comptés |

Dans tous les cas, le résultat est un brouillon à corriger devant l'image.
