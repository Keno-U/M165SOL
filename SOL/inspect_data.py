from mongo_config import get_client
from pprint import pprint

client = get_client()
db = client['restaurants']

# Prüfe alle Collections
print("=== Verfügbare Collections ===")
for col_name in db.list_collection_names():
    col = db[col_name]
    count = col.count_documents({})
    print(f"{col_name}: {count} Dokumente")
    
    # Zeige alle Dokumente (begrenzt)
    if count > 0:
        print(f"\n  Erste 3 Dokumente aus {col_name}:")
        for i, doc in enumerate(col.find().limit(3)):
            print(f"\n  Dokument {i+1}:")
            pprint({k: v for k, v in doc.items() if k != '_id'}, indent=4)
            if i >= 2:
                break

# Prüfe auch die neighborhoods Datenbank
print("\n\n=== Neighborhoods Datenbank ===")
try:
    nb_db = client['neighboorhoods']  # Beachte das Tippfehler
    print(f"Collections: {nb_db.list_collection_names()}")
    for col_name in nb_db.list_collection_names():
        col = nb_db[col_name]
        count = col.count_documents({})
        print(f"  {col_name}: {count} Dokumente")
except Exception as e:
    print(f"Fehler: {e}")
