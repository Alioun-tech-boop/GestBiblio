import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import stockage


class TestStockage(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dossier = Path(self.temp.name)
        self.patch = patch.object(stockage, "DOSSIER_DONNEES", self.dossier)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.temp.cleanup()

    def test_charger_fichier_absent(self):
        self.assertEqual(stockage.charger_donnees("livres"), [])

    def test_charger_fichier_absent_avec_defaut(self):
        self.assertEqual(
            stockage.charger_donnees("livres", {}),
            {}
        )

    def test_sauvegarder_et_charger(self):
        donnees = [{"id": 1, "titre": "Les Misérables"}]
        stockage.sauvegarder_donnees("livres", donnees)
        self.assertEqual(stockage.charger_donnees("livres"), donnees)

    def test_conserver_les_caracteres_speciaux(self):
        donnees = [{"nom": "Éléonore"}]
        stockage.sauvegarder_donnees("membres", donnees)

        with (self.dossier / "membres.json").open(
            encoding="utf-8"
        ) as fichier:
            contenu = json.load(fichier)

        self.assertEqual(contenu, donnees)


if __name__ == "__main__":
    unittest.main()