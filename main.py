print("----------------------------------------------------------------------------------------------")
print("Welcome in the Super Bank !")
print("----------------------------------------------------------------------------------------------")

from services.insert_in_database import insert_in_database
from services.update_in_database import update_in_database
from services.delete_in_database import delete_in_database
from services.display_in_database import display_in_database
from services.search_in_database import search_in_database
from services.transaction_in_database import transaction_in_database
from services.account_in_database import manage_accounts
from services.list_operations import list_operations

def main():
    while True:
        import menu
        choix = menu.display_menu()

        if choix == "1":
            insert_in_database()
        elif choix == "2":
            update_in_database()
        elif choix == "3":
            delete_in_database()
        elif choix == "4":
            display_in_database()
        elif choix == "5":
            search_in_database()
        elif choix == "6":
            transaction_in_database()
        elif choix == "7":
            manage_accounts()
        elif choix == "8":
            list_operations()
        elif choix == "9":
            print("Au revoir !")
            break
        else:
            print("Choix invalide, veuillez réessayer.")

if __name__ == "__main__":
    main()
