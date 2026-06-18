import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

def transaction_in_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Connexion MongoDB réussie.")
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return

    db = client[DB_NAME]
    clients = db["clients"]
    bank_accounts = db["bank-accounts"]
    operations = db["operations"]

    print("\nChoisissez une opération :")
    print("1 - Crédit")
    print("2 - Débit")
    print("3 - Transfert")
    choix = input("Votre choix (1/2/3) : ").strip()

    try:
        if choix == "1":
            _crediter(clients, bank_accounts, operations)
        elif choix == "2":
            _debiter(clients, bank_accounts, operations)
        elif choix == "3":
            _transferer(clients, bank_accounts, operations)
        else:
            print("Choix invalide.")
    except OperationFailure as e:
        print(f"Erreur MongoDB : {e}")
    finally:
        client.close()


def _get_account(clients, bank_accounts, nom):
    client_doc = clients.find_one({"nom": nom})
    if not client_doc:
        return None, None
    account = bank_accounts.find_one({"client_id": client_doc["_id"]})
    return client_doc, account


def _log_operation(operations, type_op, montant, account_id=None, account_source_id=None, account_dest_id=None):
    doc = {
        "type": type_op,
        "montant": montant,
        "date": datetime.now(timezone.utc),
    }
    if account_id:
        doc["account_id"] = account_id
    if account_source_id:
        doc["account_source_id"] = account_source_id
    if account_dest_id:
        doc["account_dest_id"] = account_dest_id
    operations.insert_one(doc)


def _crediter(clients, bank_accounts, operations):
    nom = input("Nom du client : ").strip()
    montant = _saisir_montant()

    client_doc, account = _get_account(clients, bank_accounts, nom)
    if not client_doc:
        print(f"Client '{nom}' introuvable.")
        return
    if not account:
        print(f"Aucun compte bancaire trouvé pour '{nom}'.")
        return

    bank_accounts.update_one({"_id": account["_id"]}, {"$inc": {"solde": montant}})
    _log_operation(operations, "credit", montant, account_id=account["_id"])
    print(f"Crédit de {montant:.2f}€ effectué pour {nom}.")


def _debiter(clients, bank_accounts, operations):
    nom = input("Nom du client : ").strip()
    montant = _saisir_montant()

    client_doc, account = _get_account(clients, bank_accounts, nom)
    if not client_doc:
        print(f"Client '{nom}' introuvable.")
        return
    if not account:
        print(f"Aucun compte bancaire trouvé pour '{nom}'.")
        return

    if account.get("solde", 0) < montant:
        print(f"Solde insuffisant ({account.get('solde', 0):.2f}€ disponible).")
        return

    bank_accounts.update_one({"_id": account["_id"]}, {"$inc": {"solde": -montant}})
    _log_operation(operations, "debit", montant, account_id=account["_id"])
    print(f"Débit de {montant:.2f}€ effectué pour {nom}.")


def _transferer(clients, bank_accounts, operations):
    source = input("Nom du client source : ").strip()
    destination = input("Nom du client destinataire : ").strip()
    montant = _saisir_montant()

    source_doc, source_account = _get_account(clients, bank_accounts, source)
    if not source_doc:
        print(f"Client source '{source}' introuvable.")
        return
    if not source_account:
        print(f"Aucun compte bancaire trouvé pour '{source}'.")
        return

    dest_doc, dest_account = _get_account(clients, bank_accounts, destination)
    if not dest_doc:
        print(f"Client destinataire '{destination}' introuvable.")
        return
    if not dest_account:
        print(f"Aucun compte bancaire trouvé pour '{destination}'.")
        return

    if source_account.get("solde", 0) < montant:
        print(f"Solde insuffisant ({source_account.get('solde', 0):.2f}€ disponible).")
        return

    bank_accounts.update_one({"_id": source_account["_id"]}, {"$inc": {"solde": -montant}})
    bank_accounts.update_one({"_id": dest_account["_id"]}, {"$inc": {"solde": montant}})
    _log_operation(operations, "transfert", montant,
                   account_source_id=source_account["_id"],
                   account_dest_id=dest_account["_id"])
    print(f"Transfert de {montant:.2f}€ de '{source}' vers '{destination}' effectué.")


def _saisir_montant() -> float:
    while True:
        try:
            montant = float(input("Montant (€) : ").strip())
            if montant <= 0:
                print("Le montant doit être positif.")
            else:
                return montant
        except ValueError:
            print("Montant invalide, veuillez entrer un nombre.")
