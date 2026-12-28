"""
Module Livres de GestBiblio
--------------------------
Gestion du catalogue : ajout, modification, suppression, consultation
et recherche de livres.

Contrat attendu avec stockage.py :
    charger_donnees("livres", defaut=[])
    sauvegarder_donnees("livres", livres)

Le fichier stockage.py de l'équipe doit exposer ces deux fonctions.
Si son interface est différente, seuls les deux adaptateurs ci-dessous
(_charger_livres et _sauvegarder_livres) sont à ajuster.

Format JSON retenu : une liste de dictionnaires.
"""

from __future__ import annotations

from typing import Any, Optional
import unicodedata


# Import du module commun de stockage.
try:
    from stockage import charger_donnees, sauvegarder_donnees
except ImportError:
    charger_donnees = None
    sauvegarder_donnees = None


FICHIER_DONNEES = "livres"
CHAMPS_MODIFIABLES = (
    "titre",
    "auteur",
    "annee",
    "categorie",
    "nombre_exemplaires",
)


class ErreurGestionLivres(Exception):
    """Erreur métier liée à la gestion du catalogue."""


def _charger_livres() -> list[dict[str, Any]]:
    """Charge le catalogue depuis stockage.py et vérifie sa structure."""
    if charger_donnees is None:
        raise RuntimeError(
            "Le module stockage.py doit fournir charger_donnees(nom, defaut=...)."
        )

    donnees = charger_donnees(FICHIER_DONNEES, defaut=[])
    if donnees is None:
        return []
    if not isinstance(donnees, list):
        raise ErreurGestionLivres(
            "Le contenu JSON des livres doit être une liste."
        )
    return donnees


def _sauvegarder_livres(livres: list[dict[str, Any]]) -> None:
    """Enregistre le catalogue via le module commun stockage.py."""
    if sauvegarder_donnees is None:
        raise RuntimeError(
            "Le module stockage.py doit fournir sauvegarder_donnees(nom, donnees)."
        )
    sauvegarder_donnees(FICHIER_DONNEES, livres)


def _normaliser(texte: str) -> str:
    """Normalise un texte pour une recherche sans tenir compte des accents."""
    texte = unicodedata.normalize("NFD", texte.casefold())
    return "".join(c for c in texte if unicodedata.category(c) != "Mn")


def _prochain_id(livres: list[dict[str, Any]]) -> int:
    """Retourne un identifiant jamais utilisé, même dans l'historique."""
    ids = [
        livre["id"]
        for livre in livres
        if isinstance(livre.get("id"), int)
        and not isinstance(livre.get("id"), bool)
    ]

    emprunts = charger_donnees("emprunts", defaut=[]) or []

    if isinstance(emprunts, list):
        ids.extend(
            emprunt["id_livre"]
            for emprunt in emprunts
            if isinstance(emprunt, dict)
            and isinstance(emprunt.get("id_livre"), int)
            and not isinstance(emprunt.get("id_livre"), bool)
        )

    return max(ids, default=0) + 1

def _valider_texte(valeur: Any, nom_champ: str) -> str:
    if not isinstance(valeur, str) or not valeur.strip():
        raise ValueError(f"Le champ « {nom_champ} » est obligatoire.")
    return valeur.strip()


def _valider_entier(valeur: Any, nom_champ: str, minimum: int = 0) -> int:
    # Refuse notamment les booléens, qui sont des sous-types de int en Python.
    if isinstance(valeur, bool):
        raise ValueError(f"« {nom_champ} » doit être un nombre entier.")
    try:
        nombre = int(valeur)
    except (TypeError, ValueError):
        raise ValueError(f"« {nom_champ} » doit être un nombre entier.") from None
    if str(valeur).strip() != str(nombre):
        raise ValueError(f"« {nom_champ} » doit être un nombre entier.")
    if nombre < minimum:
        raise ValueError(f"« {nom_champ} » doit être supérieur ou égal à {minimum}.")
    return nombre


def ajouter_livre(
    titre: str,
    auteur: str,
    annee: int,
    categorie: str,
    nombre_exemplaires: int = 1,
) -> dict[str, Any]:
    """
    Ajoute un livre et retourne le dictionnaire créé.

    Exemple :
        ajouter_livre("L'Étranger", "Albert Camus", 1942, "Roman", 3)
    """
    livre = {
        "titre": _valider_texte(titre, "titre"),
        "auteur": _valider_texte(auteur, "auteur"),
        "annee": _valider_entier(annee, "année", 0),
        "categorie": _valider_texte(categorie, "catégorie"),
        "nombre_exemplaires": _valider_entier(
            nombre_exemplaires, "nombre d'exemplaires", 1
        ),
        "exemplaires_disponibles": _valider_entier(
            nombre_exemplaires, "nombre d'exemplaires", 1
        ),
    }

    livres = _charger_livres()
    livre["id"] = _prochain_id(livres)
    livres.append(livre)
    _sauvegarder_livres(livres)
    return livre


def obtenir_livre_par_id(identifiant: int) -> Optional[dict[str, Any]]:
    """Retourne un livre à partir de son identifiant, ou None s'il est absent."""
    identifiant = _valider_entier(identifiant, "identifiant", 1)
    return next(
        (livre for livre in _charger_livres() if livre.get("id") == identifiant),
        None,
    )


def modifier_livre(identifiant: int, **modifications: Any) -> dict[str, Any]:
    """
    Modifie les champs autorisés d'un livre et retourne le livre mis à jour.

    Champs acceptés : titre, auteur, annee, categorie, nombre_exemplaires.
    Le nombre d'exemplaires ne peut pas être inférieur au nombre déjà emprunté.
    """
    identifiant = _valider_entier(identifiant, "identifiant", 1)
    champs_inconnus = set(modifications) - set(CHAMPS_MODIFIABLES)
    if champs_inconnus:
        raise ValueError(
            "Champ(s) non modifiable(s) : " + ", ".join(sorted(champs_inconnus))
        )
    if not modifications:
        raise ValueError("Aucune modification n'a été fournie.")

    livres = _charger_livres()
    for livre in livres:
        if livre.get("id") == identifiant:
            for champ, valeur in modifications.items():
                if champ in ("titre", "auteur", "categorie"):
                    livre[champ] = _valider_texte(valeur, champ)
                elif champ == "annee":
                    livre[champ] = _valider_entier(valeur, champ, 0)
                elif champ == "nombre_exemplaires":
                    nouveau_total = _valider_entier(valeur, champ, 1)
                    disponibles = int(livre.get("exemplaires_disponibles", 0))
                    empruntes = int(livre.get("nombre_exemplaires", 0)) - disponibles
                    if nouveau_total < empruntes:
                        raise ValueError(
                            "Le total ne peut pas être inférieur au nombre "
                            "d'exemplaires actuellement empruntés."
                        )
                    livre["nombre_exemplaires"] = nouveau_total
                    livre["exemplaires_disponibles"] = nouveau_total - empruntes

            _sauvegarder_livres(livres)
            return livre

    raise ErreurGestionLivres(f"Aucun livre ne possède l'identifiant {identifiant}.")


def supprimer_livre(identifiant: int) -> bool:
    """
    Supprime un livre s'il n'a aucun exemplaire emprunté.
    Retourne True si la suppression a été effectuée.
    """
    identifiant = _valider_entier(identifiant, "identifiant", 1)
    livres = _charger_livres()

    for index, livre in enumerate(livres):
        if livre.get("id") == identifiant:
            total = int(livre.get("nombre_exemplaires", 0))
            disponibles = int(livre.get("exemplaires_disponibles", total))
            if disponibles < total:
                raise ErreurGestionLivres(
                    "Suppression impossible : au moins un exemplaire est emprunté."
                )
            del livres[index]
            _sauvegarder_livres(livres)
            return True

    return False


def lister_livres() -> list[dict[str, Any]]:
    """Retourne tous les livres du catalogue."""
    return _charger_livres()


def rechercher_livre(terme: str) -> list[dict[str, Any]]:
    """
    Recherche les livres dont le titre ou l'auteur contient le terme.
    La recherche ignore la casse et les accents.
    """
    if not isinstance(terme, str) or not terme.strip():
        raise ValueError("Le terme de recherche ne peut pas être vide.")

    recherche = _normaliser(terme.strip())
    return [
        livre
        for livre in _charger_livres()
        if recherche in _normaliser(str(livre.get("titre", "")))
        or recherche in _normaliser(str(livre.get("auteur", "")))
    ]


def mettre_a_jour_disponibilite(identifiant: int, variation: int) -> dict[str, Any]:
    """
    Ajuste le nombre d'exemplaires disponibles.

    À appeler depuis emprunts.py :
      variation=-1 lors d'un emprunt ;
      variation=+1 lors d'un retour.

    Cette fonction ne remplace pas la validation complète d'un emprunt :
    emprunts.py doit aussi vérifier l'existence du membre et de l'emprunt.
    """
    identifiant = _valider_entier(identifiant, "identifiant", 1)
    if variation not in (-1, 1):
        raise ValueError("La variation doit être -1 (emprunt) ou +1 (retour).")

    livres = _charger_livres()
    for livre in livres:
        if livre.get("id") == identifiant:
            disponibles = int(livre.get("exemplaires_disponibles", 0))
            total = int(livre.get("nombre_exemplaires", 0))
            nouveau_nombre = disponibles + variation

            if nouveau_nombre < 0:
                raise ErreurGestionLivres("Aucun exemplaire n'est disponible.")
            if nouveau_nombre > total:
                raise ErreurGestionLivres(
                    "Le retour dépasse le nombre total d'exemplaires."
                )

            livre["exemplaires_disponibles"] = nouveau_nombre
            _sauvegarder_livres(livres)
            return livre

    raise ErreurGestionLivres(f"Aucun livre ne possède l'identifiant {identifiant}.")


def afficher_livres(livres: Optional[list[dict[str, Any]]] = None) -> None:
    """Affiche le catalogue dans la console."""
    livres = lister_livres() if livres is None else livres
    if not livres:
        print("Aucun livre enregistré.")
        return

    entete = (
        f"{'ID':<5} {'TITRE':<28} {'AUTEUR':<22} "
        f"{'ANNÉE':<7} {'CATÉGORIE':<16} {'DISP./TOTAL':<12}"
    )
    print(entete)
    print("-" * len(entete))
    for livre in livres:
        titre = str(livre.get("titre", ""))[:27]
        auteur = str(livre.get("auteur", ""))[:21]
        categorie = str(livre.get("categorie", ""))[:15]
        disponibles = livre.get("exemplaires_disponibles", 0)
        total = livre.get("nombre_exemplaires", 0)
        print(
            f"{livre.get('id', ''):<5} {titre:<28} {auteur:<22} "
            f"{livre.get('annee', ''):<7} {categorie:<16} "
            f"{disponibles}/{total:<12}"
        )


def menu_livres() -> None:
    """Sous-menu interactif du module Livres, appelable depuis main.py."""
    while True:
        print("\n===== GESTION DES LIVRES =====")
        print("1. Ajouter un livre")
        print("2. Modifier un livre")
        print("3. Supprimer un livre")
        print("4. Lister les livres")
        print("5. Rechercher par titre ou auteur")
        print("0. Retour au menu principal")

        choix = input("Votre choix : ").strip()
        try:
            if choix == "1":
                titre = input("Titre : ")
                auteur = input("Auteur : ")
                annee = input("Année de publication : ")
                categorie = input("Catégorie : ")
                nombre = input("Nombre d'exemplaires : ")
                livre = ajouter_livre(titre, auteur, annee, categorie, nombre)
                print(f"Livre ajouté avec succès (ID : {livre['id']}).")

            elif choix == "2":
                identifiant = input("ID du livre à modifier : ")
                print("Laissez un champ vide pour le conserver.")
                modifications = {}
                for champ, libelle in (
                    ("titre", "Nouveau titre"),
                    ("auteur", "Nouvel auteur"),
                    ("annee", "Nouvelle année"),
                    ("categorie", "Nouvelle catégorie"),
                    ("nombre_exemplaires", "Nouveau nombre d'exemplaires"),
                ):
                    valeur = input(f"{libelle} : ").strip()
                    if valeur:
                        modifications[champ] = valeur
                if not modifications:
                    print("Aucune modification demandée.")
                else:
                    modifier_livre(identifiant, **modifications)
                    print("Livre modifié avec succès.")

            elif choix == "3":
                identifiant = input("ID du livre à supprimer : ")
                if supprimer_livre(identifiant):
                    print("Livre supprimé avec succès.")
                else:
                    print("Livre introuvable.")

            elif choix == "4":
                afficher_livres()

            elif choix == "5":
                terme = input("Titre ou auteur à rechercher : ")
                afficher_livres(rechercher_livre(terme))

            elif choix == "0":
                break
            else:
                print("Choix invalide. Veuillez réessayer.")

        except (ValueError, ErreurGestionLivres, RuntimeError) as erreur:
            print(f"Erreur : {erreur}")
        except (OSError, IOError) as erreur:
            print(f"Erreur lors de l'accès aux données : {erreur}")


if __name__ == "__main__":
    menu_livres()
