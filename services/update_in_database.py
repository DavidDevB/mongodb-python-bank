import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

def update_in_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Connexion MongoDB réussie.")
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return

    db = client[DB_NAME]
    clients = db["clients"]

    client_name = input("Entrez le nom du client que vous souhaitez modifier : ")
    new_name = input("Entrez le nouveau nom : ")
    new_firstname = input("Entrez le nouveau prénom : ")
    new_address = input("Entrez la nouvelle adresse : ")
    new_phone = input("Entrez le nouveau numéric : ")

    try:
        result = clients.update_one({"nom": client_name}, {"$set": {"nom": new_name, "prenom": new_firstname, "adresse": new_address, "telephone": new_phone}})
        print(f"Document mis à jour : {result.modified_count}")
    except OperationFailure as e:
        print(f"Erreur lors de la mise à jour : {e}")
    finally:
        client.close()