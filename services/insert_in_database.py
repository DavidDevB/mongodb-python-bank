
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

def insert_in_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Connexion MongoDB réussie.")
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return

    db = client[DB_NAME]
    clients = db["clients"]

    client_name = input("Entrez le nom du client : ")
    client_prenom = input("Entrez le prénom du client : ")
    client_adresse = input("Entrez l'adresse du client : ")
    client_telephone = input("Entrez le numéric du client : ")

    try:
        result = clients.insert_one({"nom": client_name, "prenom": client_prenom, "adresse": client_adresse, "telephone": client_telephone})
        print(f"Document inséré : {result.inserted_id}")

    except OperationFailure as e:
        print(f"Erreur lors de l'insertion : {e}")
    finally:
        client.close()