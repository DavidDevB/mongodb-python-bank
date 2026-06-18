import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

def delete_in_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Connexion MongoDB réussie.")
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return

    db = client[DB_NAME]
    clients = db["clients"]

    client_name = input("Entrez le nom du client que vous souhaitez supprimer : ")

    try:
        result = clients.delete_one({"nom": client_name})
        print(f"Document supprimé : {result.deleted_count}")

    except OperationFailure as e:
        print(f"Erreur lors de la suppression : {e}")
    finally:
        client.close()