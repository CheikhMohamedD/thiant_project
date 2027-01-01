# Signaler un problème de sécurité

Signalez-le en privé, par le formulaire de GitHub : [Report a vulnerability](https://github.com/CheikhMohamedD/thiant_project/security/advisories/new). Pas d'issue publique, pas de pull request : elles sont visibles de tous.

## Ce qui compte comme problème de sécurité ici

- Une clé, un mot de passe ou un jeton dans le dépôt ou dans son historique.
- Un texte qui n'est pas `VALIDE` servi par l'API, ou un texte `VALIDE` sans nom ni date.
- Un PDF, une page scannée ou une image qui en vient, publiés dans le dépôt, l'API ou le site.
- Une donnée personnelle : adresse, numéro, voix ou visage sans accord.
- Un workflow GitHub qui pourrait lancer le code d'un inconnu ou écrire avec un jeton trop large.
- Une dépendance vulnérable dans une partie du code réellement utilisée.

Une erreur dans un vers, une lettre mal décrite ou un outil qui échoue n'est pas une faille : ouvrez une [issue « Signaler une erreur »](https://github.com/CheikhMohamedD/thiant_project/issues/new?template=erreur.yml).

## Ce qui se passe ensuite

1. Le mainteneur répond dans le fil privé du signalement.
2. Si le problème est confirmé, la correction passe par une pull request relue, comme tout le reste.
3. Un fichier publié par erreur est retiré de la branche `main` et, s'il le faut, de l'historique. Une clé publiée est changée, pas seulement effacée.

## Versions suivies

La branche `main`. Les versions étiquetées (`v1.0.0`…) viendront avec la première publication de l'API : la dernière version de chaque `/v1/`, `/v2/` servie sera suivie aussi.

## Ce que le dépôt fait déjà

- Détection des secrets, et refus d'un envoi qui en contient.
- Alertes et correctifs Dependabot, analyse CodeQL pour Python et les workflows.
- `main` protégée : pull request, relecture et vérifications obligatoires, ni force-push ni suppression.
- Étiquettes `v*` posées par les mainteneurs, jamais déplacées ni supprimées.
- `outils/depot.py` refuse un PDF, une image, une adresse e-mail ou une clé quand il les reconnaît. Il ne reconnaît pas tout : relire son diff.
