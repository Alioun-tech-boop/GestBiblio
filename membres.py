"""Module Membres de GestBiblio : inscrire, modifier, désinscrire, lister.

Format d'un membre : {"id": 1, "nom": "...", "prenom": "...", "email": "..."}
"""
import re

import stockage

FICHIER = "membres"


def lister_membres():
    """Retourne la liste de tous les membres."""
    return stockage.charger_donnees(FICHIER)


def trouver_membre(id_membre):
    """Retourne le membre ayant cet identifiant, ou None."""
    for membre in lister_membres():
        if membre["id"] == id_membre:
            return membre
    return None


def _valider(nom, prenom, email, membres, id_ignore=None):
    """Lève ValueError si les informations sont invalides."""
    if not nom or not prenom:
        raise ValueError("Le nom et le prénom sont obligatoires.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Adresse e-mail invalide.")
    for membre in membres:
        if membre["id"] != id_ignore and membre["email"] == email:
            raise ValueError("Cette adresse e-mail est déjà utilisée.")


def inscrire_membre(nom, prenom, email):
    """Inscrit un nouveau membre et le retourne."""
    membres = lister_membres()
    nom, prenom, email = nom.strip(), prenom.strip(), email.strip().lower()
    _valider(nom, prenom, email, membres)
    # Un identifiant présent dans l'historique des emprunts n'est pas réutilisé
    ids = [m["id"] for m in membres]
    ids += [e["id_membre"] for e in stockage.charger_donnees("emprunts")]
    nouvel_id = max(ids, default=0) + 1
    membre = {"id": nouvel_id, "nom": nom, "prenom": prenom, "email": email}
    membres.append(membre)
    stockage.sauvegarder_donnees(FICHIER, membres)
    return membre


def modifier_membre(id_membre, nom=None, prenom=None, email=None):
    """Modifie un membre. Un champ vide ou None reste inchangé."""
    membres = lister_membres()
    for membre in membres:
        if membre["id"] == id_membre:
            nom = (nom or "").strip() or membre["nom"]
            prenom = (prenom or "").strip() or membre["prenom"]
            email = (email or "").strip().lower() or membre["email"]
            _valider(nom, prenom, email, membres, id_ignore=id_membre)
            membre.update(nom=nom, prenom=prenom, email=email)
            stockage.sauvegarder_donnees(FICHIER, membres)
            return membre
    raise ValueError("Membre introuvable.")


def desinscrire_membre(id_membre):
    """Supprime un membre, sauf s'il a un livre non rendu."""
    membres = lister_membres()
    restants = [m for m in membres if m["id"] != id_membre]
    if len(restants) == len(membres):
        raise ValueError("Membre introuvable.")
    # Convention à valider avec le module Emprunts
    for emprunt in stockage.charger_donnees("emprunts"):
        if emprunt["id_membre"] == id_membre and not emprunt.get("date_retour"):
            raise ValueError("Ce membre a encore un livre à rendre.")
    stockage.sauvegarder_donnees(FICHIER, restants)


def _demander_id():
    saisie = input("Identifiant du membre : ").strip()
    if not saisie.isdecimal():
        raise ValueError("L'identifiant doit être un nombre.")
    return int(saisie)


def menu_membres():
    """Sous-menu des membres, à appeler depuis main.py."""
    while True:
        print("\n--- Gestion des membres ---")
        print("1. Inscrire un membre")
        print("2. Modifier un membre")
        print("3. Désinscrire un membre")
        print("4. Lister les membres")
        print("0. Retour")
        choix = input("Votre choix : ").strip()

        try:
            if choix == "1":
                membre = inscrire_membre(
                    input("Nom : "), input("Prénom : "), input("E-mail : ")
                )
                print(f"Membre inscrit avec l'identifiant {membre['id']}.")
            elif choix == "2":
                id_membre = _demander_id()
                if trouver_membre(id_membre) is None:
                    raise ValueError("Membre introuvable.")
                print("Laissez vide pour ne pas changer.")
                modifier_membre(
                    id_membre,
                    input("Nouveau nom : "),
                    input("Nouveau prénom : "),
                    input("Nouvel e-mail : "),
                )
                print("Membre modifié.")
            elif choix == "3":
                desinscrire_membre(_demander_id())
                print("Membre désinscrit.")
            elif choix == "4":
                membres = lister_membres()
                if not membres:
                    print("Aucun membre inscrit.")
                for m in membres:
                    print(f"{m['id']}. {m['nom']} {m['prenom']} ({m['email']})")
            elif choix == "0":
                return
            else:
                print("Choix invalide.")
        except ValueError as erreur:
            print(f"Erreur : {erreur}")


if __name__ == "__main__":
    menu_membres()
