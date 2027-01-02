"""Outils communs aux tests de GestBiblio.

Chaque test travaille dans un dossier temporaire : le vrai dossier data/
du projet n'est jamais lu ni modifié.
"""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import stockage


class TestAvecDonnees(unittest.TestCase):
    """Classe de base : redirige stockage.py vers un dossier temporaire."""

    def setUp(self):
        self._temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporaire.cleanup)
        self.dossier = Path(self._temporaire.name) / "data"
        patcheur = mock.patch.object(stockage, "DOSSIER_DONNEES", self.dossier)
        patcheur.start()
        self.addCleanup(patcheur.stop)

    def ecrire(self, nom, donnees):
        """Prépare un fichier JSON de test."""
        stockage.sauvegarder_donnees(nom, donnees)

    def lire(self, nom):
        """Relit un fichier JSON pour vérifier ce qui a été sauvegardé."""
        return stockage.charger_donnees(nom)


def executer_menu(menu, saisies):
    """Lance un sous-menu avec des saisies simulées.

    Renvoie tout ce que le menu a affiché. La liste des saisies doit se
    terminer par "0" pour quitter le menu.
    """
    sortie = io.StringIO()
    with mock.patch("builtins.input", side_effect=saisies), redirect_stdout(sortie):
        menu()
    return sortie.getvalue()


def un_livre(identifiant=1, titre="L'Étranger", auteur="Albert Camus",
             total=1, disponibles=None):
    """Fabrique un livre au format du catalogue."""
    return {
        "id": identifiant,
        "titre": titre,
        "auteur": auteur,
        "annee": 1942,
        "categorie": "Roman",
        "nombre_exemplaires": total,
        "exemplaires_disponibles": total if disponibles is None else disponibles,
    }


def un_membre(identifiant=1, nom="Zio", prenom="Jolene", email=None):
    """Fabrique un membre au format de membres.py."""
    return {
        "id": identifiant,
        "nom": nom,
        "prenom": prenom,
        "email": email or f"membre{identifiant}@2ie.org",
    }


def un_emprunt(id_livre=1, id_membre=1, date_emprunt="2026-12-01",
               date_retour_prevue="2026-12-15", date_retour=None):
    """Fabrique un emprunt au format de emprunts.py."""
    return {
        "id_livre": id_livre,
        "id_membre": id_membre,
        "date_emprunt": date_emprunt,
        "date_retour_prevue": date_retour_prevue,
        "date_retour": date_retour,
    }
