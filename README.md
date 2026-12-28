
# GestBiblio

## Présentation

GestBiblio est une application Python de gestion de bibliothèque.

## Fonctionnalités

- Gestion des livres
- Gestion des membres
- Gestion des emprunts
- Suivi des retours
- Consultation des statistiques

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
python -m unittest discover -s tests -v
```

## Gestion des emprunts

Un emprunt contient :
- `id_livre`
- `id_membre`
- `date_emprunt`
- `date_retour_prevue`
- `date_retour`

Règles :
- Un emprunt dure 14 jours.
- Un exemplaire doit être disponible.
- Seul le membre ayant effectué l'emprunt peut rendre le livre.

## Projet collaboratif

GestBiblio est développé en équipe dans le cadre d'un projet de programmation.
