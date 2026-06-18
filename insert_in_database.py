import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

# --- Données à insérer ---

clients_multiples = [{
    "nom": "Berdule",
    "prenom": "Paul",
    "adresse": "5 rue des pommes",
    "telephone": "0102030405",
},
{
    "nom": "Durant",
    "prenom": "Jeanne",
    "adresse": "1 rue des tulipes",
    "telephone": "0203040506",
},  
{
    "nom": "Dupont",
    "prenom": "Jean",
    "adresse": "4 chemin des roses",
    "telephone": "0304050607",
},
]

# --- Insertion ---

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

    try:
        result = clients.insert_many(clients_multiples)
        print(f"Documents insérés : {result.inserted_ids}")

    except OperationFailure as e:
        print(f"Erreur lors de l'insertion : {e}")
    finally:
        client.close()

