
"""Lecture et écriture sécurisées des fichiers JSON."""

import json
from pathlib import Path

DOSSIER_DONNEES = Path(__file__).parent / "data"


class ErreurStockage(ValueError):
    """Fichier de données illisible ou impossible à écrire."""


def charger_donnees(nom, defaut=None):
    """Charge les données JSON ou retourne une valeur par défaut."""
    chemin = DOSSIER_DONNEES / f"{nom}.json"

    if not chemin.exists():
        return [] if defaut is None else defaut

    try:
        with chemin.open("r", encoding="utf-8") as fichier:
            return json.load(fichier)
    except (json.JSONDecodeError, UnicodeDecodeError) as erreur:
        raise ErreurStockage(
            f"Le fichier {chemin.name} est mal formé."
        ) from erreur
    except OSError as erreur:
        raise ErreurStockage(f"Impossible de lire {chemin.name}.") from erreur


def sauvegarder_donnees(nom, donnees):
    """Sauvegarde les données JSON en évitant les fichiers incomplets."""
    DOSSIER_DONNEES.mkdir(parents=True, exist_ok=True)

    chemin = DOSSIER_DONNEES / f"{nom}.json"
    temporaire = chemin.with_name(chemin.name + ".tmp")

    try:
        with temporaire.open("w", encoding="utf-8") as fichier:
            json.dump(
                donnees,
                fichier,
                ensure_ascii=False,
                indent=2
            )
            fichier.flush()

        temporaire.replace(chemin)

    except OSError as erreur:
        raise ErreurStockage(f"Impossible d'écrire {chemin.name}.") from erreur

    finally:
        if temporaire.exists():
            temporaire.unlink()
