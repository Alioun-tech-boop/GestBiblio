
"""Lecture et écriture sécurisées des fichiers JSON."""

import json
from pathlib import Path

DOSSIER_DONNEES = Path(__file__).parent / "data"


def charger_donnees(nom, defaut=None):
    """Charge les données JSON ou retourne une valeur par défaut."""
    chemin = DOSSIER_DONNEES / f"{nom}.json"

    if not chemin.exists():
        return [] if defaut is None else defaut

    with chemin.open("r", encoding="utf-8") as fichier:
        return json.load(fichier)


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

    finally:
        if temporaire.exists():
            temporaire.unlink()
