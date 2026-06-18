import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

def search_in_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Connexion MongoDB réussie.")
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return

    db = client[DB_NAME]
    clients = db["clients"]

    client_name = input("Entrez le nom du client que vous souhaitez rechercher : ")
    result = clients.find_one({"nom": client_name})

    if result:
        print("Client trouvé :")
        print(result)
    else:
        print("Client non trouvé.")

    client.close()