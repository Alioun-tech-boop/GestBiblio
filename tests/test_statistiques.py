
import unittest
from unittest.mock import patch

import statistiques


class TestStatistiques(unittest.TestCase):

    def test_livres_plus_empruntes(self):
        emprunts = [
            {"id_livre": 1},
            {"id_livre": 1},
            {"id_livre": 2},
            {"id_livre": 1},
        ]

        resultat = statistiques.livres_plus_empruntes(emprunts)

        self.assertEqual(resultat[0], (1, 3))
        self.assertEqual(resultat[1], (2, 1))

    def test_membres_plus_actifs(self):
        emprunts = [
            {"id_membre": 4},
            {"id_membre": 4},
            {"id_membre": 8},
        ]

        resultat = statistiques.membres_plus_actifs(emprunts)

        self.assertEqual(resultat[0], (4, 2))
        self.assertEqual(resultat[1], (8, 1))

    def test_limite_classement(self):
        emprunts = [
            {"id_livre": 1},
            {"id_livre": 2},
            {"id_livre": 3},
        ]

        resultat = statistiques.livres_plus_empruntes(
            emprunts, limite=2
        )

        self.assertEqual(len(resultat), 2)

    def test_taux_occupation_sans_livres(self):
        with patch.object(
            statistiques.module_emprunts,
            "lister_en_cours",
            return_value=[]
        ):
            resultat = statistiques.taux_occupation([], [])

        self.assertEqual(resultat, 0)


if __name__ == "__main__":
    unittest.main()
