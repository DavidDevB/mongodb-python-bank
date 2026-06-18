import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

def display_in_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Connexion MongoDB réussie.")
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return

    db = client[DB_NAME]
    clients = db["clients"]

    for client in clients.find():
        print(client)

    client.close()