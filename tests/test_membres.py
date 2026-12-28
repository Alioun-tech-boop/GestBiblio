"""Tests du module membres.py (inscription, modification, désinscription)."""
import unittest

import membres
from tests.outils import TestAvecDonnees, executer_menu, un_emprunt, un_membre


class TestInscrireMembre(TestAvecDonnees):

    def test_inscrit_un_membre_et_le_sauvegarde(self):
        membre = membres.inscrire_membre("Zio", "Jolene", "jolene@2ie.org")
        self.assertEqual(membre, {"id": 1, "nom": "Zio", "prenom": "Jolene",
                                  "email": "jolene@2ie.org"})
        self.assertEqual(self.lire("membres"), [membre])

    def test_les_identifiants_sont_croissants(self):
        premier = membres.inscrire_membre("A", "B", "a@x.org")
        second = membres.inscrire_membre("C", "D", "c@x.org")
        self.assertEqual((premier["id"], second["id"]), (1, 2))

    def test_nettoie_les_champs_et_met_l_email_en_minuscules(self):
        membre = membres.inscrire_membre("  Zio ", " Jolene ", "  Jolene@2IE.org ")
        self.assertEqual((membre["nom"], membre["prenom"], membre["email"]),
                         ("Zio", "Jolene", "jolene@2ie.org"))

    def test_nom_ou_prenom_vide_refuse(self):
        for nom, prenom in (("", "Jolene"), ("Zio", ""), ("   ", "Jolene"), ("Zio", "  ")):
            with self.subTest(nom=nom, prenom=prenom):
                with self.assertRaisesRegex(ValueError, "obligatoires"):
                    membres.inscrire_membre(nom, prenom, "a@x.org")

    def test_email_sans_arobase_refuse(self):
        with self.assertRaisesRegex(ValueError, "e-mail invalide"):
            membres.inscrire_membre("Zio", "Jolene", "pas-un-email")

    def test_email_incomplet_refuse(self):
        for email in ("@", "a@", "@x.org", "a@x", "a b@x.org", "a@@x.org"):
            with self.subTest(email=email):
                with self.assertRaisesRegex(ValueError, "e-mail invalide"):
                    membres.inscrire_membre("Zio", "Jolene", email)

    def test_email_deja_utilise_refuse_meme_avec_une_autre_casse(self):
        membres.inscrire_membre("A", "B", "a@x.org")
        with self.assertRaisesRegex(ValueError, "déjà utilisée"):
            membres.inscrire_membre("C", "D", "A@X.ORG")
        self.assertEqual(len(self.lire("membres")), 1)

    def test_un_id_present_dans_l_historique_n_est_pas_reutilise(self):
        self.ecrire("membres", [un_membre(1)])
        self.ecrire("emprunts", [un_emprunt(id_membre=2, date_retour="2026-12-10")])
        membre = membres.inscrire_membre("Zio", "Jolene", "nouveau@x.org")
        self.assertEqual(membre["id"], 3)


class TestListerEtTrouver(TestAvecDonnees):

    def test_liste_vide(self):
        self.assertEqual(membres.lister_membres(), [])

    def test_liste_tous_les_membres(self):
        self.ecrire("membres", [un_membre(1), un_membre(2)])
        self.assertEqual(len(membres.lister_membres()), 2)

    def test_trouver_un_membre(self):
        self.ecrire("membres", [un_membre(1), un_membre(2, nom="Tougma")])
        self.assertEqual(membres.trouver_membre(2)["nom"], "Tougma")

    def test_trouver_un_membre_absent(self):
        self.assertIsNone(membres.trouver_membre(5))


class TestModifierMembre(TestAvecDonnees):

    def setUp(self):
        super().setUp()
        self.ecrire("membres", [
            un_membre(1, "Zio", "Jolene", "jolene@2ie.org"),
            un_membre(2, "Tougma", "Trevor", "trevor@2ie.org"),
        ])

    def test_modifie_un_seul_champ(self):
        membre = membres.modifier_membre(1, nom="Kabore")
        self.assertEqual((membre["nom"], membre["prenom"], membre["email"]),
                         ("Kabore", "Jolene", "jolene@2ie.org"))
        self.assertEqual(self.lire("membres")[0]["nom"], "Kabore")

    def test_champs_vides_ou_none_restent_inchanges(self):
        membre = membres.modifier_membre(1, nom="", prenom="   ", email=None)
        self.assertEqual((membre["nom"], membre["prenom"], membre["email"]),
                         ("Zio", "Jolene", "jolene@2ie.org"))

    def test_modifie_tous_les_champs_et_normalise_l_email(self):
        membre = membres.modifier_membre(1, "Ndiaye", "Alioun", " ALIOUN@2ie.org ")
        self.assertEqual((membre["nom"], membre["prenom"], membre["email"]),
                         ("Ndiaye", "Alioun", "alioun@2ie.org"))

    def test_garder_son_propre_email_est_autorise(self):
        membre = membres.modifier_membre(1, email="jolene@2ie.org")
        self.assertEqual(membre["email"], "jolene@2ie.org")

    def test_email_d_un_autre_membre_refuse(self):
        with self.assertRaisesRegex(ValueError, "déjà utilisée"):
            membres.modifier_membre(1, email="trevor@2ie.org")
        self.assertEqual(self.lire("membres")[0]["email"], "jolene@2ie.org")

    def test_email_invalide_refuse(self):
        with self.assertRaisesRegex(ValueError, "e-mail invalide"):
            membres.modifier_membre(1, email="sans-arobase")

    def test_membre_introuvable(self):
        with self.assertRaisesRegex(ValueError, "introuvable"):
            membres.modifier_membre(99, nom="X")


class TestDesinscrireMembre(TestAvecDonnees):

    def setUp(self):
        super().setUp()
        self.ecrire("membres", [un_membre(1), un_membre(2)])

    def test_desinscrit_un_membre_sans_emprunt(self):
        membres.desinscrire_membre(1)
        self.assertEqual([m["id"] for m in self.lire("membres")], [2])

    def test_membre_introuvable(self):
        with self.assertRaisesRegex(ValueError, "introuvable"):
            membres.desinscrire_membre(99)

    def test_refuse_si_un_livre_n_est_pas_rendu(self):
        self.ecrire("emprunts", [un_emprunt(id_membre=1)])
        with self.assertRaisesRegex(ValueError, "livre à rendre"):
            membres.desinscrire_membre(1)
        self.assertEqual(len(self.lire("membres")), 2)

    def test_autorise_si_tous_les_livres_sont_rendus(self):
        self.ecrire("emprunts", [un_emprunt(id_membre=1, date_retour="2026-12-10")])
        membres.desinscrire_membre(1)
        self.assertEqual([m["id"] for m in self.lire("membres")], [2])

    def test_l_emprunt_d_un_autre_membre_ne_bloque_pas(self):
        self.ecrire("emprunts", [un_emprunt(id_membre=2)])
        membres.desinscrire_membre(1)
        self.assertEqual([m["id"] for m in self.lire("membres")], [2])


class TestMenuMembres(TestAvecDonnees):

    def test_inscrire_un_membre(self):
        sortie = executer_menu(membres.menu_membres,
                               ["1", "Zio", "Jolene", "jolene@2ie.org", "0"])
        self.assertIn("Membre inscrit avec l'identifiant 1.", sortie)
        self.assertEqual(len(self.lire("membres")), 1)

    def test_inscription_invalide_affiche_l_erreur(self):
        sortie = executer_menu(membres.menu_membres, ["1", "Zio", "Jolene", "faux", "0"])
        self.assertIn("Erreur : Adresse e-mail invalide.", sortie)
        self.assertEqual(self.lire("membres"), [])

    def test_modifier_un_membre(self):
        self.ecrire("membres", [un_membre(1)])
        sortie = executer_menu(membres.menu_membres, ["2", "1", "Kabore", "", "", "0"])
        self.assertIn("Membre modifié.", sortie)
        self.assertEqual(self.lire("membres")[0]["nom"], "Kabore")

    def test_modifier_un_membre_introuvable(self):
        sortie = executer_menu(membres.menu_membres, ["2", "99", "0"])
        self.assertIn("Erreur : Membre introuvable.", sortie)

    def test_identifiant_non_numerique(self):
        sortie = executer_menu(membres.menu_membres, ["3", "abc", "0"])
        self.assertIn("L'identifiant doit être un nombre.", sortie)

    def test_desinscrire_un_membre(self):
        self.ecrire("membres", [un_membre(1)])
        sortie = executer_menu(membres.menu_membres, ["3", "1", "0"])
        self.assertIn("Membre désinscrit.", sortie)
        self.assertEqual(self.lire("membres"), [])

    def test_desinscrire_avec_livre_non_rendu(self):
        self.ecrire("membres", [un_membre(1)])
        self.ecrire("emprunts", [un_emprunt(id_membre=1)])
        sortie = executer_menu(membres.menu_membres, ["3", "1", "0"])
        self.assertIn("Ce membre a encore un livre à rendre.", sortie)

    def test_lister_les_membres(self):
        self.ecrire("membres", [un_membre(1, "Zio", "Jolene", "j@2ie.org")])
        sortie = executer_menu(membres.menu_membres, ["4", "0"])
        self.assertIn("1. Zio Jolene (j@2ie.org)", sortie)

    def test_lister_sans_membre(self):
        sortie = executer_menu(membres.menu_membres, ["4", "0"])
        self.assertIn("Aucun membre inscrit.", sortie)

    def test_choix_invalide(self):
        sortie = executer_menu(membres.menu_membres, ["x", "0"])
        self.assertIn("Choix invalide.", sortie)


if __name__ == "__main__":
    unittest.main()
