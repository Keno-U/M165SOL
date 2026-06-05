import bson
from mongo_config import get_client
from pathlib import Path

# Pfad zu den BSON-Dateien
bson_dir = Path("C:/Users/ustal/Downloads/db_restaurants/db_restaurants")

try:
    client = get_client()
    db = client['restaurants']
    
    # Lösche alte Collections
    print("Lösche alte Collections...")
    if 'restaurants' in db.list_collection_names():
        db['restaurants'].drop()
    if 'neighborhoods' in db.list_collection_names():
        db['neighborhoods'].drop()
    
    # Importiere restaurants.bson
    print("\nImportiere restaurants.bson...")
    restaurants_file = bson_dir / "restaurants.bson"
    with open(restaurants_file, 'rb') as f:
        data = f.read()
    
    docs = bson.decode_all(data)
    result = db['restaurants'].insert_many(docs)
    print(f"✅ {len(result.inserted_ids)} Restaurant-Dokumente importiert")
    
    # Importiere neighborhoods.bson
    print("\nImportiere neighborhoods.bson...")
    neighborhoods_file = bson_dir / "neighborhoods.bson"
    with open(neighborhoods_file, 'rb') as f:
        data = f.read()
    
    docs = bson.decode_all(data)
    result = db['neighborhoods'].insert_many(docs)
    print(f"✅ {len(result.inserted_ids)} Neighborhood-Dokumente importiert")
    
    # Bestätigung
    print("\n=== Import-Zusammenfassung ===")
    restaurants_count = db['restaurants'].count_documents({})
    neighborhoods_count = db['neighborhoods'].count_documents({})
    print(f"Restaurants: {restaurants_count}")
    print(f"Neighborhoods: {neighborhoods_count}")
    
    # Zeige ein Beispiel-Dokument
    print("\n=== Beispiel Restaurant ===")
    sample_restaurant = db['restaurants'].find_one()
    if sample_restaurant:
        print(f"Name: {sample_restaurant.get('name', 'N/A')}")
        print(f"Borough: {sample_restaurant.get('borough', 'N/A')}")
        print(f"Cuisine: {sample_restaurant.get('cuisine', 'N/A')}")
    
    print("\n✅ Import erfolgreich abgeschlossen!")
    
except FileNotFoundError as e:
    print(f"❌ Datei nicht gefunden: {e}")
except Exception as e:
    print(f"❌ Fehler beim Import: {type(e).__name__}: {e}")
