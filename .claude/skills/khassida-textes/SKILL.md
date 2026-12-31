---
name: khassida-textes
description: "Règles pour tout texte de khassida dans ce projet : transcription, statut, source, différences entre copies, traduction, publication par l'API ou par Git. Use when transcribing, correcting, checking, displaying, publishing or generating any khassida text, title, meaning or biography, or when the user says « transcris », « corrige le vers », « valide », « traduis », « publie le texte », « acrostiche », « variante »."
---

# khassida-textes

## Règles absolues

1. **Ne rien écrire de mémoire.** Ni vers, ni mot, ni titre, ni traduction, ni fait d'une biographie. Un texte vient d'un PDF ou d'une personne nommée.
2. **Ne rien corriger.** On transcrit ce que porte la page, même si l'autre copie dit autre chose. La différence va dans `variantes.csv`.
3. **Illisible : `⟨?⟩`.** Jamais une supposition.
4. **Un outil ne valide pas, une IA non plus.** Le statut `VALIDE` demande une personne compétente, son nom et la date, dans `validations` de la fiche.
5. **Un brouillon ne sort pas de l'ordinateur.** Ni dans Git, ni dans l'API, ni dans une issue ou une PR. `outils/depot.py` et `outils/api.py` le refusent.
6. **Dans les tests et les exemples** : `[texte validé]`, jamais un vrai vers.

## Statuts

`ABSENT` → `BROUILLON` → `A_VALIDER` → `VALIDE`. Une IA peut aller jusqu'à `A_VALIDER`, après relecture devant l'image et contrôles passés.

## Où regarder

| Sujet | Page |
|---|---|
| Règles de transcription | `docs/transcrire.md` |
| Lettres qui trompent (fa, qaf, dal) | `docs/lettres.md` |
| Types de texte et Unicode | `docs/types-de-texte.md` |
| Contrôles et validation | `docs/verification.md` |
| Droits sur les PDF | `docs/licence.md` |

## Checklist

- [ ] Chaque caractère vient d'une source, désignée par `khassida:beuyit:demi-vers`
- [ ] Différences notées dans `variantes.csv`, sans choisir
- [ ] Statut honnête, « Pas vérifié » rempli dans le jalon
- [ ] `outils/controler.py` passe
