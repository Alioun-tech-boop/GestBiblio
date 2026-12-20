"""Tests du module livres.py (catalogue)."""
import unittest

import livres
from tests.outils import TestAvecDonnees, executer_menu, un_emprunt, un_livre


class TestAjouterLivre(TestAvecDonnees):

    def test_ajoute_un_livre_et_le_sauvegarde(self):
        livre = livres.ajouter_livre("L'Étranger", "Albert Camus", 1942, "Roman", 3)
        self.assertEqual(livre["id"], 1)
        self.assertEqual(livre["titre"], "L'Étranger")
        self.assertEqual(livre["nombre_exemplaires"], 3)
        self.assertEqual(livre["exemplaires_disponibles"], 3)
        self.assertEqual(self.lire("livres"), [livre])

    def test_un_exemplaire_par_defaut(self):
        livre = livres.ajouter_livre("Dune", "Frank Herbert", 1965, "SF")
        self.assertEqual(livre["nombre_exemplaires"], 1)

    def test_les_identifiants_sont_croissants(self):
        premier = livres.ajouter_livre("A", "B", 2000, "C")
        second = livres.ajouter_livre("D", "E", 2001, "F")
        self.assertEqual((premier["id"], second["id"]), (1, 2))

    def test_les_textes_sont_nettoyes(self):
        livre = livres.ajouter_livre("  Dune  ", " Frank Herbert ", 1965, " SF ")
        self.assertEqual(
            (livre["titre"], livre["auteur"], livre["categorie"]),
            ("Dune", "Frank Herbert", "SF"),
        )

    def test_accepte_les_nombres_saisis_en_texte(self):
        livre = livres.ajouter_livre("Dune", "Frank Herbert", "1965", "SF", "2")
        self.assertEqual((livre["annee"], livre["nombre_exemplaires"]), (1965, 2))

    def test_un_id_present_dans_l_historique_n_est_pas_reutilise(self):
        self.ecrire("livres", [un_livre(identifiant=1)])
        self.ecrire("emprunts", [un_emprunt(id_livre=2)])
        livre = livres.ajouter_livre("Dune", "Frank Herbert", 1965, "SF")
        self.assertEqual(livre["id"], 3)

    def test_champs_invalides_sont_refuses(self):
        cas = {
            "titre vide": ("", "Auteur", 2000, "Cat", 1),
            "titre blanc": ("   ", "Auteur", 2000, "Cat", 1),
            "titre absent": (None, "Auteur", 2000, "Cat", 1),
            "auteur vide": ("Titre", "", 2000, "Cat", 1),
            "catégorie vide": ("Titre", "Auteur", 2000, "", 1),
            "année texte": ("Titre", "Auteur", "abc", "Cat", 1),
            "année négative": ("Titre", "Auteur", -5, "Cat", 1),
            "année décimale": ("Titre", "Auteur", 2000.5, "Cat", 1),
            "année booléenne": ("Titre", "Auteur", True, "Cat", 1),
            "zéro exemplaire": ("Titre", "Auteur", 2000, "Cat", 0),
            "exemplaires négatifs": ("Titre", "Auteur", 2000, "Cat", -2),
            "exemplaires décimaux": ("Titre", "Auteur", 2000, "Cat", "2.5"),
        }
        for nom, arguments in cas.items():
            with self.subTest(nom):
                with self.assertRaises(ValueError):
                    livres.ajouter_livre(*arguments)

    def test_rien_n_est_sauvegarde_en_cas_d_erreur(self):
        with self.assertRaises(ValueError):
            livres.ajouter_livre("", "Auteur", 2000, "Cat")
        self.assertEqual(self.lire("livres"), [])


class TestObtenirLivre(TestAvecDonnees):

    def test_trouve_un_livre(self):
        self.ecrire("livres", [un_livre(1), un_livre(2, titre="Dune")])
        self.assertEqual(livres.obtenir_livre_par_id(2)["titre"], "Dune")

    def test_renvoie_none_si_absent(self):
        self.assertIsNone(livres.obtenir_livre_par_id(5))

    def test_identifiant_invalide(self):
        for valeur in (0, -1, "abc"):
            with self.subTest(valeur=valeur):
                with self.assertRaises(ValueError):
                    livres.obtenir_livre_par_id(valeur)


class TestModifierLivre(TestAvecDonnees):

    def test_modifie_plusieurs_champs(self):
        self.ecrire("livres", [un_livre(1)])
        livre = livres.modifier_livre(1, titre="La Peste", annee="1947")
        self.assertEqual((livre["titre"], livre["annee"]), ("La Peste", 1947))
        self.assertEqual(self.lire("livres")[0]["titre"], "La Peste")

    def test_champ_non_modifiable_refuse(self):
        self.ecrire("livres", [un_livre(1)])
        for champ in ("id", "exemplaires_disponibles", "inconnu"):
            with self.subTest(champ=champ):
                with self.assertRaises(ValueError):
                    livres.modifier_livre(1, **{champ: 5})

    def test_sans_modification_refuse(self):
        self.ecrire("livres", [un_livre(1)])
        with self.assertRaises(ValueError):
            livres.modifier_livre(1)

    def test_livre_inconnu(self):
        self.ecrire("livres", [un_livre(1)])
        with self.assertRaises(livres.ErreurGestionLivres):
            livres.modifier_livre(99, titre="X")

    def test_identifiant_invalide(self):
        with self.assertRaises(ValueError):
            livres.modifier_livre("abc", titre="X")

    def test_augmenter_le_total_augmente_les_disponibles(self):
        self.ecrire("livres", [un_livre(1, total=2, disponibles=1)])
        livre = livres.modifier_livre(1, nombre_exemplaires=5)
        self.assertEqual((livre["nombre_exemplaires"], livre["exemplaires_disponibles"]), (5, 4))

    def test_reduire_le_total_jusqu_au_nombre_emprunte(self):
        self.ecrire("livres", [un_livre(1, total=3, disponibles=1)])
        livre = livres.modifier_livre(1, nombre_exemplaires=2)
        self.assertEqual((livre["nombre_exemplaires"], livre["exemplaires_disponibles"]), (2, 0))

    def test_total_inferieur_aux_empruntes_refuse(self):
        self.ecrire("livres", [un_livre(1, total=3, disponibles=0)])
        with self.assertRaises(ValueError):
            livres.modifier_livre(1, nombre_exemplaires=2)
        self.assertEqual(self.lire("livres")[0]["nombre_exemplaires"], 3)

    def test_valeur_invalide_ne_change_rien(self):
        self.ecrire("livres", [un_livre(1)])
        with self.assertRaises(ValueError):
            livres.modifier_livre(1, titre="Nouveau", annee="abc")
        self.assertEqual(self.lire("livres")[0]["titre"], "L'Étranger")


class TestSupprimerLivre(TestAvecDonnees):

    def test_supprime_un_livre_disponible(self):
        self.ecrire("livres", [un_livre(1), un_livre(2, titre="Dune")])
        self.assertTrue(livres.supprimer_livre(1))
        self.assertEqual([l["id"] for l in self.lire("livres")], [2])

    def test_livre_introuvable_renvoie_false(self):
        self.ecrire("livres", [un_livre(1)])
        self.assertFalse(livres.supprimer_livre(42))
        self.assertEqual(len(self.lire("livres")), 1)

    def test_livre_emprunte_ne_peut_pas_etre_supprime(self):
        self.ecrire("livres", [un_livre(1, total=2, disponibles=1)])
        with self.assertRaises(livres.ErreurGestionLivres):
            livres.supprimer_livre(1)
        self.assertEqual(len(self.lire("livres")), 1)

    def test_identifiant_invalide(self):
        with self.assertRaises(ValueError):
            livres.supprimer_livre("abc")


class TestListerEtRechercher(TestAvecDonnees):

    def setUp(self):
        super().setUp()
        self.ecrire("livres", [
            un_livre(1, titre="L'Étranger", auteur="Albert Camus"),
            un_livre(2, titre="La Peste", auteur="Albert Camus"),
            un_livre(3, titre="Dune", auteur="Frank Herbert"),
        ])

    def test_lister_renvoie_tout_le_catalogue(self):
        self.assertEqual(len(livres.lister_livres()), 3)

    def test_lister_catalogue_vide(self):
        self.ecrire("livres", [])
        self.assertEqual(livres.lister_livres(), [])

    def test_recherche_par_titre(self):
        self.assertEqual([l["id"] for l in livres.rechercher_livre("dune")], [3])

    def test_recherche_par_auteur(self):
        self.assertEqual([l["id"] for l in livres.rechercher_livre("camus")], [1, 2])

    def test_recherche_ignore_la_casse(self):
        self.assertEqual(len(livres.rechercher_livre("DUNE")), 1)

    def test_recherche_ignore_les_accents(self):
        self.assertEqual([l["id"] for l in livres.rechercher_livre("etranger")], [1])
        self.assertEqual(len(livres.rechercher_livre("ÉTRANGER")), 1)

    def test_recherche_partielle(self):
        self.assertEqual(len(livres.rechercher_livre("alb")), 2)

    def test_recherche_sans_resultat(self):
        self.assertEqual(livres.rechercher_livre("zzz"), [])

    def test_terme_vide_refuse(self):
        for terme in ("", "   ", None, 12):
            with self.subTest(terme=terme):
                with self.assertRaises(ValueError):
                    livres.rechercher_livre(terme)


class TestMettreAJourDisponibilite(TestAvecDonnees):

    def test_emprunt_retire_un_exemplaire(self):
        self.ecrire("livres", [un_livre(1, total=2)])
        livre = livres.mettre_a_jour_disponibilite(1, -1)
        self.assertEqual(livre["exemplaires_disponibles"], 1)
        self.assertEqual(self.lire("livres")[0]["exemplaires_disponibles"], 1)

    def test_retour_ajoute_un_exemplaire(self):
        self.ecrire("livres", [un_livre(1, total=2, disponibles=1)])
        self.assertEqual(livres.mettre_a_jour_disponibilite(1, 1)["exemplaires_disponibles"], 2)

    def test_aucun_exemplaire_disponible(self):
        self.ecrire("livres", [un_livre(1, total=1, disponibles=0)])
        with self.assertRaises(livres.ErreurGestionLivres):
            livres.mettre_a_jour_disponibilite(1, -1)

    def test_retour_au_dela_du_total(self):
        self.ecrire("livres", [un_livre(1, total=1)])
        with self.assertRaises(livres.ErreurGestionLivres):
            livres.mettre_a_jour_disponibilite(1, 1)

    def test_variation_invalide(self):
        self.ecrire("livres", [un_livre(1, total=3)])
        for variation in (0, 2, -2):
            with self.subTest(variation=variation):
                with self.assertRaises(ValueError):
                    livres.mettre_a_jour_disponibilite(1, variation)

    def test_livre_inconnu(self):
        with self.assertRaises(livres.ErreurGestionLivres):
            livres.mettre_a_jour_disponibilite(7, -1)


class TestAffichage(TestAvecDonnees):

    def test_afficher_catalogue_vide(self):
        sortie = executer_menu(livres.afficher_livres, [])
        self.assertIn("Aucun livre enregistré.", sortie)

    def test_afficher_catalogue(self):
        self.ecrire("livres", [un_livre(1, titre="Dune", auteur="Frank Herbert", total=3, disponibles=2)])
        sortie = executer_menu(livres.afficher_livres, [])
        for texte in ("TITRE", "Dune", "Frank Herbert", "2/3"):
            self.assertIn(texte, sortie)

    def test_titre_trop_long_est_tronque(self):
        self.ecrire("livres", [un_livre(1, titre="T" * 50)])
        sortie = executer_menu(livres.afficher_livres, [])
        self.assertIn("T" * 27, sortie)
        self.assertNotIn("T" * 28, sortie)


class TestMenuLivres(TestAvecDonnees):

    def test_ajouter_un_livre(self):
        sortie = executer_menu(livres.menu_livres,
                               ["1", "Dune", "Frank Herbert", "1965", "SF", "2", "0"])
        self.assertIn("Livre ajouté avec succès (ID : 1).", sortie)
        self.assertEqual(self.lire("livres")[0]["titre"], "Dune")

    def test_ajout_avec_saisie_invalide_affiche_l_erreur(self):
        sortie = executer_menu(livres.menu_livres,
                               ["1", "Dune", "Frank Herbert", "abc", "SF", "2", "0"])
        self.assertIn("Erreur :", sortie)
        self.assertEqual(self.lire("livres"), [])

    def test_modifier_un_livre(self):
        self.ecrire("livres", [un_livre(1)])
        sortie = executer_menu(livres.menu_livres, ["2", "1", "La Peste", "", "", "", "", "0"])
        self.assertIn("Livre modifié avec succès.", sortie)
        self.assertEqual(self.lire("livres")[0]["titre"], "La Peste")

    def test_modifier_sans_rien_changer(self):
        self.ecrire("livres", [un_livre(1)])
        sortie = executer_menu(livres.menu_livres, ["2", "1", "", "", "", "", "", "0"])
        self.assertIn("Aucune modification demandée.", sortie)

    def test_supprimer_un_livre(self):
        self.ecrire("livres", [un_livre(1)])
        sortie = executer_menu(livres.menu_livres, ["3", "1", "0"])
        self.assertIn("Livre supprimé avec succès.", sortie)
        self.assertEqual(self.lire("livres"), [])

    def test_supprimer_un_livre_introuvable(self):
        sortie = executer_menu(livres.menu_livres, ["3", "9", "0"])
        self.assertIn("Livre introuvable.", sortie)

    def test_supprimer_un_livre_emprunte(self):
        self.ecrire("livres", [un_livre(1, total=1, disponibles=0)])
        sortie = executer_menu(livres.menu_livres, ["3", "1", "0"])
        self.assertIn("Suppression impossible", sortie)

    def test_lister_et_rechercher(self):
        self.ecrire("livres", [un_livre(1, titre="Dune"), un_livre(2, titre="La Peste")])
        sortie = executer_menu(livres.menu_livres, ["4", "5", "peste", "0"])
        self.assertIn("Dune", sortie)
        self.assertIn("La Peste", sortie)

    def test_choix_invalide(self):
        sortie = executer_menu(livres.menu_livres, ["9", "0"])
        self.assertIn("Choix invalide", sortie)


if __name__ == "__main__":
    unittest.main()
