import os
from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"


def _connect():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        return client
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return None


def manage_accounts():
    print("\n--- Gestion des comptes bancaires ---")
    print("1. Créer un compte")
    print("2. Consulter un compte")
    print("3. Modifier un compte")
    print("4. Supprimer un compte")
    print("5. Lister tous les comptes")
    choix = input("Votre choix : ").strip()

    client = _connect()
    if not client:
        return

    db = client[DB_NAME]
    clients_col = db["clients"]
    accounts_col = db["bank-accounts"]
    accounts_col.create_index([("client_id", ASCENDING)])

    try:
        if choix == "1":
            _create_account(clients_col, accounts_col)
        elif choix == "2":
            _consult_account(clients_col, accounts_col)
        elif choix == "3":
            _update_account(clients_col, accounts_col)
        elif choix == "4":
            _delete_account(clients_col, accounts_col)
        elif choix == "5":
            _list_accounts(clients_col, accounts_col)
        else:
            print("Choix invalide.")
    except OperationFailure as e:
        print(f"Erreur MongoDB : {e}")
    finally:
        client.close()


def _find_client(clients_col, nom):
    client_doc = clients_col.find_one({"nom": nom})
    if not client_doc:
        print(f"Client '{nom}' introuvable.")
    return client_doc


def _select_account(accounts_col, client_doc):
    accounts = list(accounts_col.find({"client_id": client_doc["_id"]}))
    if not accounts:
        print(f"Aucun compte trouvé pour '{client_doc['nom']}'.")
        return None

    if len(accounts) == 1:
        return accounts[0]

    print(f"\nComptes de {client_doc['nom']} {client_doc.get('prenom', '')} :")
    for i, acc in enumerate(accounts, 1):
        print(f"  {i}. [{acc.get('type', 'N/A')}] N°{acc.get('numero', '?')} — Solde : {acc.get('solde', 0):.2f} €")

    while True:
        choix = input("Sélectionnez un compte : ").strip()
        if choix.isdigit() and 1 <= int(choix) <= len(accounts):
            return accounts[int(choix) - 1]
        print("Sélection invalide.")


def _create_account(clients_col, accounts_col):
    nom = input("Nom du client : ").strip()
    client_doc = _find_client(clients_col, nom)
    if not client_doc:
        return

    while True:
        try:
            solde = float(input("Solde initial (€) : ").strip())
            if solde < 0:
                print("Le solde initial ne peut pas être négatif.")
            else:
                break
        except ValueError:
            print("Montant invalide.")

    type_compte = input("Type de compte (courant/épargne) [courant] : ").strip() or "courant"
    numero = accounts_col.count_documents({"client_id": client_doc["_id"]}) + 1

    result = accounts_col.insert_one({
        "client_id": client_doc["_id"],
        "numero": numero,
        "type": type_compte,
        "solde": solde,
    })
    print(f"Compte N°{numero} ({type_compte}) créé pour '{nom}' — ID : {result.inserted_id}")


def _consult_account(clients_col, accounts_col):
    nom = input("Nom du client : ").strip()
    client_doc = _find_client(clients_col, nom)
    if not client_doc:
        return

    account = _select_account(accounts_col, client_doc)
    if not account:
        return

    print(f"\nCompte N°{account.get('numero', '?')} de {client_doc['nom']} {client_doc.get('prenom', '')} :")
    print(f"  ID    : {account['_id']}")
    print(f"  Type  : {account.get('type', 'N/A')}")
    print(f"  Solde : {account.get('solde', 0):.2f} €")


def _update_account(clients_col, accounts_col):
    nom = input("Nom du client : ").strip()
    client_doc = _find_client(clients_col, nom)
    if not client_doc:
        return

    account = _select_account(accounts_col, client_doc)
    if not account:
        return

    print(f"Compte actuel — Type : {account.get('type', 'N/A')} | Solde : {account.get('solde', 0):.2f} €")
    print("Laissez vide pour conserver la valeur actuelle.")

    nouveau_type = input(f"Nouveau type [{account.get('type', '')}] : ").strip()
    nouveau_solde_str = input(f"Nouveau solde [{account.get('solde', 0):.2f}] : ").strip()

    updates = {}
    if nouveau_type:
        updates["type"] = nouveau_type
    if nouveau_solde_str:
        try:
            updates["solde"] = float(nouveau_solde_str)
        except ValueError:
            print("Montant invalide, solde non modifié.")

    if not updates:
        print("Aucune modification effectuée.")
        return

    accounts_col.update_one({"_id": account["_id"]}, {"$set": updates})
    print("Compte mis à jour avec succès.")


def _delete_account(clients_col, accounts_col):
    nom = input("Nom du client : ").strip()
    client_doc = _find_client(clients_col, nom)
    if not client_doc:
        return

    account = _select_account(accounts_col, client_doc)
    if not account:
        return

    confirmation = input(
        f"Confirmer la suppression du compte N°{account.get('numero', '?')} de '{nom}' ? (o/n) : "
    ).strip().lower()
    if confirmation != "o":
        print("Suppression annulée.")
        return

    accounts_col.delete_one({"_id": account["_id"]})
    print(f"Compte N°{account.get('numero', '?')} de '{nom}' supprimé.")


def _list_accounts(clients_col, accounts_col):
    accounts = list(accounts_col.find().sort("client_id", ASCENDING))
    if not accounts:
        print("Aucun compte bancaire enregistré.")
        return

    print(f"\n{'Nom':<20} {'Prénom':<15} {'N°':>4}  {'Type':<12} {'Solde':>12}")
    print("-" * 68)
    for acc in accounts:
        client_doc = clients_col.find_one({"_id": acc.get("client_id")})
        nom = client_doc.get("nom", "?") if client_doc else "?"
        prenom = client_doc.get("prenom", "?") if client_doc else "?"
        numero = acc.get("numero", "?")
        type_c = acc.get("type", "N/A")
        solde = acc.get("solde", 0)
        print(f"{nom:<20} {prenom:<15} {numero:>4}  {type_c:<12} {solde:>11.2f} €")
