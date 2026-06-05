from mongo_config import get_client

try:
    client = get_client()
    
    # Liste alle Datenbanken auf
    databases = client.list_database_names()
    print("Datenbanken:", databases)
    print()
    
    # Prüfe die 'restaurants' Datenbank
    db = client['restaurants']
    collections = db.list_collection_names()
    print(f"Collections in 'restaurants': {collections}")
    print()
    
    # Zähle Dokumente in jeder Collection
    for col_name in collections:
        collection = db[col_name]
        doc_count = collection.count_documents({})
        print(f"  - {col_name}: {doc_count} Dokumente")
        
        # Zeige ein Beispiel-Dokument
        sample = collection.find_one()
        if sample:
            print(f"    Beispiel: {list(sample.keys())[:5]}...")
    
    print("\n✅ Verbindung erfolgreich!")
    
except Exception as e:
    print(f"❌ Fehler: {type(e).__name__}: {e}")
