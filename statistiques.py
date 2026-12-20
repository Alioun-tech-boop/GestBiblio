"""Module Statistiques de GestBiblio."""
from collections import Counter

import emprunts as module_emprunts
import livres as module_livres
import membres as module_membres
from stockage import charger_donnees


def livres_plus_empruntes(emprunts, limite=5):
    """Liste de (id_livre, nombre d'emprunts), du plus au moins emprunté."""
    return Counter(e["id_livre"] for e in emprunts).most_common(limite)


def membres_plus_actifs(emprunts, limite=5):
    """Liste de (id_membre, nombre d'emprunts), du plus au moins actif."""
    return Counter(e["id_membre"] for e in emprunts).most_common(limite)


def taux_occupation(emprunts, livres):
    """Pourcentage des exemplaires actuellement empruntés."""
    total = sum(livre["nombre_exemplaires"] for livre in livres)
    if total == 0:
        return 0.0
    return 100 * len(module_emprunts.lister_en_cours(emprunts)) / total


def _afficher_classement(classement, noms):
    if not classement:
        print("Aucun emprunt enregistré.")
    for rang, (identifiant, nombre) in enumerate(classement, start=1):
        nom = noms.get(identifiant, f"ID {identifiant} (supprimé)")
        print(f"{rang}. {nom} : {nombre} emprunt(s)")


def menu_stats():
    """Sous-menu des statistiques, à appeler depuis main.py."""
    while True:
        print("\n--- Statistiques ---")
        print("1. Livres les plus empruntés")
        print("2. Membres les plus actifs")
        print("3. Taux d'occupation")
        print("0. Retour")
        choix = input("Votre choix : ").strip()
        emprunts = charger_donnees("emprunts", defaut=[])

        if choix == "1":
            titres = {l["id"]: l["titre"] for l in module_livres.lister_livres()}
            _afficher_classement(livres_plus_empruntes(emprunts), titres)
        elif choix == "2":
            noms = {m["id"]: f"{m['nom']} {m['prenom']}"
                    for m in module_membres.lister_membres()}
            _afficher_classement(membres_plus_actifs(emprunts), noms)
        elif choix == "3":
            taux = taux_occupation(emprunts, module_livres.lister_livres())
            print(f"Taux d'occupation : {taux:.1f} %")
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    menu_stats()
