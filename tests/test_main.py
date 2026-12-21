"""Tests de main.py (menu principal)."""
import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

import main


def lancer(saisies, menus=None):
    """Exécute main.main() avec des saisies simulées et renvoie l'affichage."""
    sortie = io.StringIO()
    contexte_menus = mock.patch.dict(main.MENUS, menus or {}, clear=bool(menus))
    with contexte_menus, mock.patch("builtins.input", side_effect=saisies), \
            redirect_stdout(sortie):
        main.main()
    return sortie.getvalue()


class TestMenuPrincipal(unittest.TestCase):

    def test_les_quatre_modules_sont_branches(self):
        self.assertEqual(
            [libelle for libelle, _ in main.MENUS.values()],
            ["Livres", "Membres", "Emprunts", "Statistiques"],
        )

    def test_les_entrees_pointent_vers_les_bons_sous_menus(self):
        import emprunts, livres, membres, stats
        attendu = {"1": livres.menu_livres, "2": membres.menu_membres,
                   "3": emprunts.menu_emprunts, "4": stats.menu_stats}
        for touche, fonction in attendu.items():
            with self.subTest(touche=touche):
                self.assertIs(main.MENUS[touche][1], fonction)

    def test_le_menu_affiche_toutes_les_entrees(self):
        sortie = io.StringIO()
        with redirect_stdout(sortie):
            main.afficher_menu()
        for texte in ("GESTBIBLIO", "1. Livres", "2. Membres", "3. Emprunts",
                      "4. Statistiques", "0. Quitter"):
            self.assertIn(texte, sortie.getvalue())

    def test_quitter(self):
        self.assertIn("Au revoir !", lancer(["0"]))

    def test_choix_invalide_puis_quitter(self):
        sortie = lancer(["9", "", "0"])
        self.assertEqual(sortie.count("Choix invalide."), 2)

    def test_appelle_le_sous_menu_choisi(self):
        faux = mock.Mock()
        lancer(["1", "0"], menus={"1": ("Test", faux)})
        faux.assert_called_once_with()

    def test_revient_au_menu_apres_un_sous_menu(self):
        faux = mock.Mock()
        sortie = lancer(["1", "1", "0"], menus={"1": ("Test", faux)})
        self.assertEqual(faux.call_count, 2)
        self.assertEqual(sortie.count("===== GESTBIBLIO ====="), 3)

    def test_les_espaces_autour_du_choix_sont_ignores(self):
        faux = mock.Mock()
        lancer(["  1  ", "0"], menus={"1": ("Test", faux)})
        faux.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
