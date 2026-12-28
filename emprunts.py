"""Module Emprunts de GestBiblio.

Un emprunt est un dictionnaire :
{
    "id_livre": 3,
    "id_membre": 7,
    "date_emprunt": "2026-12-17",
    "date_retour_prevue": "2026-12-31",
    "date_retour": None        # None tant que le livre n'est pas rendu
}

Les livres et les membres sont des listes de dictionnaires qui ont
chacun une clé "id".
"""

from datetime import date, timedelta
import livres as module_livres
import membres as module_membres
import stockage

DUREE_EMPRUNT = 14  # nombre de jours avant la date de retour prévue


# Fonctions d'aide

def livre_existe(livres, id_livre):
    """Renvoie True si le livre existe."""
    for livre in livres:
        if livre["id"] == id_livre:
            return True
    return False


def membre_existe(membres, id_membre):
    """Renvoie True si le membre existe."""
    for membre in membres:
        if membre["id"] == id_membre:
            return True
    return False


def livre_disponible(livres, id_livre):
    """Renvoie True s'il reste au moins un exemplaire."""
    for livre in livres:
        if livre["id"] == id_livre:
            return livre["exemplaires_disponibles"] > 0
    return False


# ---------- Emprunter ----------

def emprunter(emprunts, livres, membres, id_livre, id_membre):
    """Enregistre un emprunt et le renvoie.

    Lève une ValueError si le livre ou le membre n'existe pas,
    ou si le livre est déjà emprunté.
    """
    if not livre_existe(livres, id_livre):
        raise ValueError("Ce livre n'existe pas.")
    if not membre_existe(membres, id_membre):
        raise ValueError("Ce membre n'existe pas.")
    if not livre_disponible(livres, id_livre):
        raise ValueError("Aucun exemplaire disponible.")

    aujourdhui = date.today()
    retour_prevu = aujourdhui + timedelta(days=DUREE_EMPRUNT)

    emprunt = {
        "id_livre": id_livre,
        "id_membre": id_membre,
        "date_emprunt": aujourdhui.isoformat(),
        "date_retour_prevue": retour_prevu.isoformat(),
        "date_retour": None
    }
    emprunts.append(emprunt)
    return emprunt


# ---------- Rendre ----------

def rendre(emprunts, id_livre, id_membre):
    """Marque l'emprunt de ce membre comme rendu et le renvoie."""
    for emprunt in emprunts:
        if (emprunt["id_livre"] == id_livre
                and emprunt["id_membre"] == id_membre
                and emprunt["date_retour"] is None):
            emprunt["date_retour"] = date.today().isoformat()
            return emprunt
    raise ValueError("Ce membre n'a pas emprunté ce livre.")


# ---------- Lister ----------

def lister_en_cours(emprunts):
    """Renvoie la liste des emprunts pas encore rendus."""
    en_cours = []
    for emprunt in emprunts:
        if emprunt["date_retour"] is None:
            en_cours.append(emprunt)
    return en_cours


def lister_en_retard(emprunts):
    """Renvoie la liste des emprunts en cours dont la date prévue est dépassée."""
    aujourdhui = date.today()
    en_retard = []
    for emprunt in lister_en_cours(emprunts):
        retour_prevu = date.fromisoformat(emprunt["date_retour_prevue"])
        if retour_prevu < aujourdhui:
            en_retard.append(emprunt)
    return en_retard
