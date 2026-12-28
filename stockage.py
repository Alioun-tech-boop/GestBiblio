"""Lecture et écriture des fichiers JSON.

VERSION PROVISOIRE : à valider en équipe (carte « Conventions »).
"""
import json
from pathlib import Path

DOSSIER_DONNEES = Path(__file__).parent / "data"


def charger_donnees(nom, defaut=None):
    """Retourne le contenu de data/<nom>.json, ou defaut ([]) si absent."""
    chemin = DOSSIER_DONNEES / f"{nom}.json"
    if not chemin.exists():
        return [] if defaut is None else defaut
    with chemin.open(encoding="utf-8") as fichier:
        return json.load(fichier)


def sauvegarder_donnees(nom, donnees):
    """Écrit les données dans data/<nom>.json."""
    DOSSIER_DONNEES.mkdir(exist_ok=True)
    with (DOSSIER_DONNEES / f"{nom}.json").open("w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False, indent=2)
