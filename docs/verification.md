# Vérification

Un texte passe par deux séries de contrôles : l'outil d'abord, une personne ensuite. Seule la seconde rend un texte publiable.

## Les statuts

| Statut | Sens |
|---|---|
| `ABSENT` | Rien n'est transcrit |
| `BROUILLON` | Transcrit, pas encore relu |
| `A_VALIDER` | Relu devant l'image, contrôles automatiques passés |
| `VALIDE` | Lu et accepté par une personne compétente, avec son nom et la date |

Seul un texte `VALIDE` est publié.

## Contrôles automatiques

| Contrôle | État |
|---|---|
| Le PDF est bien celui de la fiche (empreinte) | en place |
| Autant de beuyits dans les deux PDF | en place |
| Chaque caractère appartient à la liste autorisée | en place |
| Aucun demi-vers vide, aucun `⟨?⟩` restant | en place |
| Une seule voyelle par lettre | en place |
| La forme de chaque lettre correspond à sa place dans le mot | en place, pour `wakana-haqqan` |
| La première lettre de chaque beuyit suit l'acrostiche | en place, pour `wakana-haqqan` |
| Les deux moitiés de chaque beuyit riment, et chaque demi-vers suit le mètre | en place, pour `tuhfatou` |
| Second avis : une lecture de l'image par macOS, comparée au texte | en place, pour l'imprimé |
| Les différences entre les deux textes sont toutes dans `variantes.csv` | au J3 |

Tout se lance avec `.venv/bin/python outils/controler.py`. Ces contrôles demandent les PDF : GitHub ne les fait pas.

## L'acrostiche

Les premières lettres des 152 beuyits forment six phrases qui se suivent, tirées de trois passages du Coran. Le détail est dans le [jalon J2](jalons/J2-texte-de-l-imprime.md).

C'est un contrôle précieux : un vers oublié ou déplacé casserait la suite. L'outil le vérifie à chaque passage. Une personne compétente doit encore confirmer l'acrostiche.

## La rime et le mètre

Un poème sans acrostiche se contrôle par sa forme. Un vers est une suite réglée de syllabes brèves et longues : un mot perdu la casse presque toujours, une voyelle oubliée neuf fois sur dix. Une voyelle mise pour une autre ne se voit presque jamais. Les mesures sont dans le [jalon J11](jalons/J11-tuhfatou.md).

## Contrôle humain

1. Lire chaque demi-vers devant la calligraphie, dans [Comparer](comparer.md).
2. Trancher les différences, ou les garder signalées.
3. Donner son accord par khassida entière, avec son nom et la date.

Pour le premier texte, une seconde personne relit 10 % des vers, sans voir la première lecture. Leur désaccord mesure la qualité des règles.
