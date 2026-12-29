"""Test de bout en bout : les 4 modules et stockage.py travaillent ensemble."""
import unittest

import emprunts
import livres
import membres
import statistiques
import stockage
from tests.outils import TestAvecDonnees


class TestScenarioComplet(TestAvecDonnees):

    def emprunter(self, id_livre, id_membre):
        """Reproduit ce que fait le menu des emprunts."""
        liste = stockage.charger_donnees("emprunts", defaut=[])
        emprunts.emprunter(liste, livres.lister_livres(), membres.lister_membres(),
                           id_livre, id_membre)
        livres.mettre_a_jour_disponibilite(id_livre, -1)
        stockage.sauvegarder_donnees("emprunts", liste)

    def rendre(self, id_livre, id_membre):
        liste = stockage.charger_donnees("emprunts", defaut=[])
        emprunts.rendre(liste, id_livre, id_membre)
        livres.mettre_a_jour_disponibilite(id_livre, 1)
        stockage.sauvegarder_donnees("emprunts", liste)

    def test_vie_d_un_emprunt(self):
        livre = livres.ajouter_livre("Dune", "Frank Herbert", 1965, "SF", 1)
        membre = membres.inscrire_membre("Zio", "Jolene", "jolene@2ie.org")

        # Emprunt : le livre n'est plus disponible
        self.emprunter(livre["id"], membre["id"])
        self.assertEqual(livres.obtenir_livre_par_id(livre["id"])["exemplaires_disponibles"], 0)
        self.assertEqual(len(emprunts.lister_en_cours(self.lire("emprunts"))), 1)

        # Un deuxiÃ¨me emprunt du mÃªme livre est refusÃ©
        with self.assertRaisesRegex(ValueError, "Aucun exemplaire"):
            self.emprunter(livre["id"], membre["id"])

        # Tant que le livre n'est pas rendu, on ne supprime ni le livre ni le membre
        with self.assertRaises(livres.ErreurGestionLivres):
            livres.supprimer_livre(livre["id"])
        with self.assertRaises(ValueError):
            membres.desinscrire_membre(membre["id"])

        # Statistiques pendant l'emprunt
        liste = self.lire("emprunts")
        self.assertEqual(statistiques.livres_plus_empruntes(liste), [(livre["id"], 1)])
        self.assertEqual(statistiques.membres_plus_actifs(liste), [(membre["id"], 1)])
        self.assertAlmostEqual(statistiques.taux_occupation(liste, livres.lister_livres()), 100.0)

        # Retour : tout redevient possible
        self.rendre(livre["id"], membre["id"])
        self.assertEqual(livres.obtenir_livre_par_id(livre["id"])["exemplaires_disponibles"], 1)
        self.assertAlmostEqual(
            statistiques.taux_occupation(self.lire("emprunts"), livres.lister_livres()), 0.0)
        membres.desinscrire_membre(membre["id"])
        self.assertTrue(livres.supprimer_livre(livre["id"]))

    def test_les_identifiants_de_l_historique_ne_sont_pas_reutilises(self):
        livre = livres.ajouter_livre("Dune", "Frank Herbert", 1965, "SF")
        membre = membres.inscrire_membre("Zio", "Jolene", "jolene@2ie.org")
        self.emprunter(livre["id"], membre["id"])
        self.rendre(livre["id"], membre["id"])
        membres.desinscrire_membre(membre["id"])
        livres.supprimer_livre(livre["id"])

        nouveau_livre = livres.ajouter_livre("La Peste", "Albert Camus", 1947, "Roman")
        nouveau_membre = membres.inscrire_membre("Tougma", "Trevor", "trevor@2ie.org")
        self.assertNotEqual(nouveau_livre["id"], livre["id"])
        self.assertNotEqual(nouveau_membre["id"], membre["id"])

    def test_plusieurs_exemplaires_et_plusieurs_membres(self):
        livre = livres.ajouter_livre("Dune", "Frank Herbert", 1965, "SF", 2)
        premier = membres.inscrire_membre("A", "A", "a@2ie.org")
        second = membres.inscrire_membre("B", "B", "b@2ie.org")
        troisieme = membres.inscrire_membre("C", "C", "c@2ie.org")

        self.emprunter(livre["id"], premier["id"])
        self.emprunter(livre["id"], second["id"])
        with self.assertRaises(ValueError):
            self.emprunter(livre["id"], troisieme["id"])

        liste = self.lire("emprunts")
        self.assertEqual(statistiques.livres_plus_empruntes(liste), [(livre["id"], 2)])
        self.assertAlmostEqual(statistiques.taux_occupation(liste, livres.lister_livres()), 100.0)


if __name__ == "__main__":
    unittest.main()

