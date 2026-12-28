"""Tests du module emprunts.py (emprunter, rendre, lister)."""
import unittest
from datetime import date
from unittest import mock

import emprunts
from tests.outils import (TestAvecDonnees, executer_menu, un_emprunt, un_livre,
                          un_membre)


class FausseDate(date):
    """Date dont « aujourd'hui » est fixé, pour des tests reproductibles."""

    @classmethod
    def today(cls):
        return date(2026, 12, 17)


def date_figee():
    return mock.patch("emprunts.date", FausseDate)


class TestFonctionsDAide(unittest.TestCase):

    def setUp(self):
        self.livres = [un_livre(1, total=1, disponibles=1), un_livre(2, total=1, disponibles=0)]
        self.membres = [un_membre(1)]

    def test_livre_existe(self):
        self.assertTrue(emprunts.livre_existe(self.livres, 1))
        self.assertFalse(emprunts.livre_existe(self.livres, 9))

    def test_membre_existe(self):
        self.assertTrue(emprunts.membre_existe(self.membres, 1))
        self.assertFalse(emprunts.membre_existe(self.membres, 9))

    def test_livre_disponible(self):
        self.assertTrue(emprunts.livre_disponible(self.livres, 1))
        self.assertFalse(emprunts.livre_disponible(self.livres, 2))

    def test_livre_inexistant_n_est_pas_disponible(self):
        self.assertFalse(emprunts.livre_disponible(self.livres, 9))


class TestEmprunter(unittest.TestCase):

    def setUp(self):
        self.livres = [un_livre(1, total=1, disponibles=1), un_livre(2, total=1, disponibles=0)]
        self.membres = [un_membre(1)]
        self.liste = []

    def test_enregistre_un_emprunt(self):
        with date_figee():
            emprunt = emprunts.emprunter(self.liste, self.livres, self.membres, 1, 1)
        self.assertEqual(emprunt, {
            "id_livre": 1,
            "id_membre": 1,
            "date_emprunt": "2026-12-17",
            "date_retour_prevue": "2026-12-31",
            "date_retour": None,
        })
        self.assertEqual(self.liste, [emprunt])

    def test_la_duree_est_de_14_jours(self):
        self.assertEqual(emprunts.DUREE_EMPRUNT, 14)

    def test_livre_inexistant(self):
        with self.assertRaisesRegex(ValueError, "livre n'existe pas"):
            emprunts.emprunter(self.liste, self.livres, self.membres, 9, 1)
        self.assertEqual(self.liste, [])

    def test_membre_inexistant(self):
        with self.assertRaisesRegex(ValueError, "membre n'existe pas"):
            emprunts.emprunter(self.liste, self.livres, self.membres, 1, 9)
        self.assertEqual(self.liste, [])

    def test_aucun_exemplaire_disponible(self):
        with self.assertRaisesRegex(ValueError, "Aucun exemplaire"):
            emprunts.emprunter(self.liste, self.livres, self.membres, 2, 1)
        self.assertEqual(self.liste, [])


class TestRendre(unittest.TestCase):

    def test_marque_l_emprunt_comme_rendu(self):
        liste = [un_emprunt(1, 1)]
        with date_figee():
            emprunt = emprunts.rendre(liste, 1, 1)
        self.assertEqual(emprunt["date_retour"], "2026-12-17")
        self.assertEqual(liste[0]["date_retour"], "2026-12-17")

    def test_ne_rend_que_l_emprunt_du_bon_membre(self):
        liste = [un_emprunt(1, 1), un_emprunt(1, 2)]
        emprunts.rendre(liste, 1, 2)
        self.assertIsNone(liste[0]["date_retour"])
        self.assertIsNotNone(liste[1]["date_retour"])

    def test_membre_qui_n_a_pas_emprunte_ce_livre(self):
        with self.assertRaisesRegex(ValueError, "pas emprunté"):
            emprunts.rendre([un_emprunt(1, 1)], 1, 2)

    def test_on_ne_rend_pas_deux_fois_le_meme_livre(self):
        liste = [un_emprunt(1, 1)]
        emprunts.rendre(liste, 1, 1)
        with self.assertRaises(ValueError):
            emprunts.rendre(liste, 1, 1)

    def test_un_livre_peut_etre_rempreinte_puis_rendu(self):
        liste = [un_emprunt(1, 1, date_retour="2026-12-05"), un_emprunt(1, 1)]
        emprunts.rendre(liste, 1, 1)
        self.assertEqual(liste[0]["date_retour"], "2026-12-05")
        self.assertIsNotNone(liste[1]["date_retour"])


class TestListes(unittest.TestCase):

    def test_en_cours_ignore_les_emprunts_rendus(self):
        liste = [un_emprunt(1, 1), un_emprunt(2, 1, date_retour="2026-12-05")]
        self.assertEqual(emprunts.lister_en_cours(liste), [liste[0]])

    def test_en_cours_sans_emprunt(self):
        self.assertEqual(emprunts.lister_en_cours([]), [])

    def test_en_retard_apres_la_date_prevue(self):
        liste = [un_emprunt(1, 1, date_retour_prevue="2026-12-16")]
        with date_figee():
            self.assertEqual(emprunts.lister_en_retard(liste), liste)

    def test_pas_en_retard_le_jour_de_l_echeance(self):
        liste = [un_emprunt(1, 1, date_retour_prevue="2026-12-17")]
        with date_figee():
            self.assertEqual(emprunts.lister_en_retard(liste), [])

    def test_pas_en_retard_avant_l_echeance(self):
        liste = [un_emprunt(1, 1, date_retour_prevue="2026-12-31")]
        with date_figee():
            self.assertEqual(emprunts.lister_en_retard(liste), [])

    def test_un_livre_rendu_en_retard_n_est_plus_en_retard(self):
        liste = [un_emprunt(1, 1, date_retour_prevue="2026-12-01", date_retour="2026-12-10")]
        with date_figee():
            self.assertEqual(emprunts.lister_en_retard(liste), [])


class TestMenuEmprunts(TestAvecDonnees):

    def preparer(self, livres=None, membres=None, liste=None):
        self.ecrire("livres", livres if livres is not None else [un_livre(1, total=1)])
        self.ecrire("membres", membres if membres is not None else [un_membre(1)])
        self.ecrire("emprunts", liste if liste is not None else [])

    def test_emprunter_met_a_jour_les_emprunts_et_la_disponibilite(self):
        self.preparer()
        sortie = executer_menu(emprunts.menu_emprunts, ["1", "1", "1", "0"])
        self.assertIn("Emprunt enregistré.", sortie)
        enregistres = self.lire("emprunts")
        self.assertEqual(len(enregistres), 1)
        self.assertIsNone(enregistres[0]["date_retour"])
        self.assertEqual(self.lire("livres")[0]["exemplaires_disponibles"], 0)

    def test_emprunter_un_livre_indisponible(self):
        self.preparer(livres=[un_livre(1, total=1, disponibles=0)])
        sortie = executer_menu(emprunts.menu_emprunts, ["1", "1", "1", "0"])
        self.assertIn("Erreur : Aucun exemplaire disponible.", sortie)
        self.assertEqual(self.lire("emprunts"), [])
        self.assertEqual(self.lire("livres")[0]["exemplaires_disponibles"], 0)

    def test_emprunter_un_membre_inconnu(self):
        self.preparer()
        sortie = executer_menu(emprunts.menu_emprunts, ["1", "1", "9", "0"])
        self.assertIn("Erreur : Ce membre n'existe pas.", sortie)
        self.assertEqual(self.lire("livres")[0]["exemplaires_disponibles"], 1)

    def test_rendre_met_a_jour_les_emprunts_et_la_disponibilite(self):
        self.preparer(livres=[un_livre(1, total=1, disponibles=0)], liste=[un_emprunt(1, 1)])
        sortie = executer_menu(emprunts.menu_emprunts, ["2", "1", "1", "0"])
        self.assertIn("Livre rendu.", sortie)
        self.assertIsNotNone(self.lire("emprunts")[0]["date_retour"])
        self.assertEqual(self.lire("livres")[0]["exemplaires_disponibles"], 1)

    def test_rendre_un_livre_non_emprunte(self):
        self.preparer()
        sortie = executer_menu(emprunts.menu_emprunts, ["2", "1", "1", "0"])
        self.assertIn("Erreur : Ce membre n'a pas emprunté ce livre.", sortie)
        self.assertEqual(self.lire("livres")[0]["exemplaires_disponibles"], 1)

    def test_identifiant_non_numerique(self):
        self.preparer()
        sortie = executer_menu(emprunts.menu_emprunts, ["1", "abc", "0"])
        self.assertIn("L'identifiant doit être un nombre.", sortie)

    def test_afficher_les_emprunts_en_cours(self):
        self.preparer(liste=[un_emprunt(1, 1, date_retour_prevue="2099-01-01"),
                             un_emprunt(2, 1, date_retour="2026-12-05")])
        sortie = executer_menu(emprunts.menu_emprunts, ["3", "0"])
        self.assertIn("Livre 1 - Membre 1 - à rendre le 2099-01-01", sortie)
        self.assertNotIn("Livre 2", sortie)

    def test_aucun_emprunt_en_cours(self):
        self.preparer()
        sortie = executer_menu(emprunts.menu_emprunts, ["3", "0"])
        self.assertIn("Aucun emprunt.", sortie)

    def test_afficher_les_emprunts_en_retard(self):
        self.preparer(liste=[un_emprunt(1, 1, date_retour_prevue="2000-01-01"),
                             un_emprunt(2, 1, date_retour_prevue="2099-01-01")])
        sortie = executer_menu(emprunts.menu_emprunts, ["4", "0"])
        self.assertIn("Livre 1 - Membre 1 - à rendre le 2000-01-01", sortie)
        self.assertNotIn("Livre 2", sortie)

    def test_choix_invalide(self):
        self.preparer()
        sortie = executer_menu(emprunts.menu_emprunts, ["x", "0"])
        self.assertIn("Choix invalide.", sortie)


if __name__ == "__main__":
    unittest.main()
