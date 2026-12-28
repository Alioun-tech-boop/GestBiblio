"""Point d'entrée de GestBiblio : menu principal de la bibliothèque."""
from emprunts import menu_emprunts
from livres import menu_livres
from membres import menu_membres
from statistiques import menu_stats
from stockage import ErreurStockage

# Chaque module ajoute ici son entrée : (libellé, fonction du sous-menu)
MENUS = {
    "1": ("Livres", menu_livres),
    "2": ("Membres", menu_membres),
    "3": ("Emprunts", menu_emprunts),
    "4": ("Statistiques", menu_stats),
}


def afficher_menu():
    print("\n===== GESTBIBLIO =====")
    for touche, (libelle, _) in MENUS.items():
        print(f"{touche}. {libelle}")
    print("0. Quitter")


def main():
    while True:
        afficher_menu()
        choix = input("Votre choix : ").strip()
        if choix == "0":
            print("Au revoir !")
            return
        if choix in MENUS:
            try:
                MENUS[choix][1]()
            except ErreurStockage as erreur:
                print(f"Erreur : {erreur}")
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nAu revoir !")
