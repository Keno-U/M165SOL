from __future__ import annotations

from pymongo.errors import ServerSelectionTimeoutError

from mongo_config import get_client


def press_any_key() -> None:
    input("\nPress any button to return")


def choose_name(prompt: str, candidates: list[str]) -> str | None:
    if not candidates:
        print("No items available")
        press_any_key()
        return None

    name = input(prompt).strip()
    if not name:
        print("Bitte einen Namen eingeben.")
        return None

    if name not in candidates:
        print(f"'{name}' ist nicht vorhanden. Bitte erneut versuchen.")
        return None

    return name


def list_databases(client):
    databases = [db for db in client.list_database_names() if db not in ("admin", "local", "config")]
    if not databases:
        print("No Database")
        press_any_key()
        return None

    print("Databases")
    for name in databases:
        print(f" - {name}")
    return databases


def list_collections(db):
    collections = db.list_collection_names()
    if not collections:
        print("No Collection")
        press_any_key()
        return None

    print("\nCollections")
    for name in collections:
        print(f" - {name}")
    return collections


def list_documents(collection):
    documents = list(collection.find({}, {"_id": 1}))
    if not documents:
        print("No Document")
        press_any_key()
        return None

    print("\nDocuments")
    for doc in documents:
        print(f" - {doc['_id']}")
    return [str(doc["_id"]) for doc in documents]


def show_document(collection, document_id: str) -> None:
    from bson import ObjectId

    query = {"_id": document_id}
    if ObjectId.is_valid(document_id):
        query = {"_id": ObjectId(document_id)}

    document = collection.find_one(query)
    if not document:
        print("Document nicht gefunden.")
        press_any_key()
        return

    print("\nDocument content")
    for key, value in document.items():
        print(f"{key}: {value}")
    press_any_key()


def main() -> None:
    try:
        client = get_client()
        databases = list_databases(client)
        if not databases:
            return

        db_name = None
        while db_name is None:
            db_name = choose_name("\nSelect Database: ", databases)

        db = client[db_name]
        collections = list_collections(db)
        if not collections:
            return

        collection_name = None
        while collection_name is None:
            collection_name = choose_name("\nSelect Collection: ", collections)

        collection = db[collection_name]
        document_ids = list_documents(collection)
        if not document_ids:
            return

        doc_id = None
        while doc_id is None:
            doc_id = choose_name("\nSelect Document: ", document_ids)

        show_document(collection, doc_id)

    except ServerSelectionTimeoutError:
        print("Verbindung zur MongoDB fehlgeschlagen. Bitte Connection-String und Netzwerk prüfen.")
    except EnvironmentError as err:
        print(err)


if __name__ == "__main__":
    main()
