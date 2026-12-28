# GestBiblio

## Présentation

GestBiblio est une application Python de gestion de bibliothèque.

## Fonctionnalités

- Gestion des livres
- Gestion des membres
- Gestion des emprunts
- Suivi des retours
- Consultation des statistiques

## Emprunts

Un emprunt contient : `id_livre`, `id_membre`, `date_emprunt`,
`date_retour_prevue` et `date_retour` (vide tant que le livre n'est pas rendu).

- Un emprunt dure 14 jours.
- Il faut qu'un exemplaire soit disponible.
- Seul le membre qui a un emprunt en cours sur ce livre peut le rendre.

## Structure des données

Les fichiers sont créés dans le dossier `data/`.

`livres.json` :

```json
[{"id": 1, "titre": "L'Étranger", "auteur": "Albert Camus", "annee": 1942,
  "categorie": "Roman", "nombre_exemplaires": 3, "exemplaires_disponibles": 2}]
```

`membres.json` :

```json
[{"id": 1, "nom": "Nom", "prenom": "Prénom", "email": "membre@example.org"}]
```

`emprunts.json` :

```json
[{"id_livre": 1, "id_membre": 1, "date_emprunt": "2026-12-01",
  "date_retour_prevue": "2026-12-15", "date_retour": null}]
```

## Technologies

- Python 3
- JSON
- Git et GitHub

## Lancement

```bash
python main.py
```

## Tests

```bash
python -m unittest discover -s tests -t . -v
python -m unittest discover -s filesTests -v
```

## Projet collaboratif

GestBiblio est développé en équipe dans le cadre d'un projet de programmation.