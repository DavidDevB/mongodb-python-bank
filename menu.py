
def display_menu():
    print("\n=== Super Bank — Menu principal ===")
    print("1. Ajouter un client")
    print("2. Modifier un client")
    print("3. Supprimer un client")
    print("4. Afficher tous les clients")
    print("5. Rechercher un client")
    print("6. Effectuer une transaction")
    print("7. Gérer les comptes bancaires")
    print("8. Afficher toutes les transactions")
    print("9. Quitter")

    choix = input("Entrez votre choix : ").strip()
    return choix
