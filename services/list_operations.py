import os
from dotenv import load_dotenv
from pymongo import MongoClient, DESCENDING
from pymongo.errors import ConnectionFailure

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "banque"

WIDTH = 52
SEP = "═" * WIDTH


def list_operations():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
    except ConnectionFailure as e:
        print(f"Impossible de se connecter à MongoDB : {e}")
        return

    db = client[DB_NAME]
    operations_col = db["operations"]
    accounts_col = db["bank-accounts"]
    clients_col = db["clients"]

    ops = list(operations_col.find().sort("date", DESCENDING))
    if not ops:
        print("Aucune opération enregistrée.")
        client.close()
        return

    print(f"\n  {len(ops)} opération(s) — de la plus récente à la plus ancienne\n")

    for op in ops:
        _print_operation(op, accounts_col, clients_col)

    client.close()


def _resolve_account(accounts_col, clients_col, account_id):
    """Retourne une chaîne 'Nom Prénom (type N°n)' pour un account_id."""
    if not account_id:
        return "?"
    acc = accounts_col.find_one({"_id": account_id})
    if not acc:
        return "compte inconnu"
    cli = clients_col.find_one({"_id": acc.get("client_id")})
    nom = f"{cli.get('nom', '?')} {cli.get('prenom', '')}" if cli else "?"
    detail = f"{acc.get('type', 'N/A')} N°{acc.get('numero', '?')}"
    return f"{nom.strip()} ({detail})"


def _print_operation(op, accounts_col, clients_col):
    type_op = op.get("type", "?")
    montant = op.get("montant", 0)
    date = op.get("date")
    date_str = date.strftime("%d/%m/%Y à %H:%M:%S") if date else "date inconnue"

    LABELS = {
        "credit":   ("↑", "CRÉDIT  "),
        "debit":    ("↓", "DÉBIT   "),
        "transfert": ("↔", "TRANSFERT"),
    }
    icone, label = LABELS.get(type_op, ("?", type_op.upper()))

    print(f"╔{SEP}╗")
    print(f"║  {icone} {label:<12}  {date_str:<{WIDTH - 18}}║")
    print(f"╠{SEP}╣")

    if type_op in ("credit", "debit"):
        titulaire = _resolve_account(accounts_col, clients_col, op.get("account_id"))
        signe = "+" if type_op == "credit" else "-"
        print(f"║  {'Compte':<10}: {titulaire:<{WIDTH - 15}}║")
        print(f"║  {'Montant':<10}: {signe} {montant:>10.2f} €{' ' * (WIDTH - 27)}║")

    elif type_op == "transfert":
        source = _resolve_account(accounts_col, clients_col, op.get("account_source_id"))
        dest = _resolve_account(accounts_col, clients_col, op.get("account_dest_id"))
        print(f"║  {'De':<10}: {source:<{WIDTH - 15}}║")
        print(f"║  {'Vers':<10}: {dest:<{WIDTH - 15}}║")
        print(f"║  {'Montant':<10}:   {montant:>10.2f} €{' ' * (WIDTH - 27)}║")

    print(f"╚{SEP}╝\n")
