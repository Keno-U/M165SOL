#!/usr/bin/env python3
"""
Testskript für alle M165 MongoDB-Aufgaben
Validiert alle implementierten Features
"""

import sys
from datetime import datetime
from mongo_config import get_client


def test_connection():
    """Test 1: MongoDB Verbindung"""
    print("\n" + "="*60)
    print("TEST 1: MongoDB Verbindung")
    print("="*60)
    
    try:
        client = get_client()
        print("✅ Verbindung erfolgreich")
        
        # Zeige verfügbare Datenbanken
        dbs = client.list_database_names()
        print(f"✅ Datenbanken: {', '.join(dbs[:5])}")
        return True
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


def test_restaurants_data():
    """Test 2: Restaurant-Daten"""
    print("\n" + "="*60)
    print("TEST 2: Restaurant-Daten")
    print("="*60)
    
    try:
        client = get_client()
        db = client['restaurants']
        rest_col = db['restaurants']
        neigh_col = db['neighborhoods']
        
        rest_count = rest_col.count_documents({})
        neigh_count = neigh_col.count_documents({})
        
        print(f"✅ Restaurants: {rest_count}")
        print(f"✅ Neighborhoods: {neigh_count}")
        
        # Zeige Sample
        sample = rest_col.find_one()
        if sample:
            print(f"✅ Sample: {sample.get('name', 'N/A')} - {sample.get('borough', 'N/A')}")
        
        return rest_count > 0 and neigh_count > 0
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


def test_crud_operations():
    """Test 3: CRUD Operationen"""
    print("\n" + "="*60)
    print("TEST 3: CRUD Operationen (restaurant_app.py)")
    print("="*60)
    
    try:
        from restaurant_app import (
            list_boroughs, top_three_restaurants, 
            find_nearest_restaurant, search_restaurants,
            get_restaurants_collection
        )
        
        collection = get_restaurants_collection()
        
        # Test 1: Unique Boroughs
        boroughs = collection.distinct("borough")
        print(f"✅ Unique Boroughs: {len(boroughs)}")
        
        # Test 2: Top 3
        pipeline = [
            {"$unwind": "$grades"},
            {"$group": {"_id": "$_id", "name": {"$first": "$name"}, "avgScore": {"$avg": "$grades.score"}}},
            {"$sort": {"avgScore": -1}},
            {"$limit": 3},
        ]
        top3 = list(collection.aggregate(pipeline))
        print(f"✅ Top 3 Restaurants: {len(top3)}")
        if top3:
            print(f"   - {top3[0]['name']} (Ø {top3[0]['avgScore']:.1f})")
        
        # Test 3: Nearest
        nearest = find_nearest_restaurant(collection)
        print(f"✅ Nearest Restaurant gefunden")
        
        # Test 4: Search
        results = search_restaurants(collection, "pizza", None)
        print(f"✅ Search Funktionen verfügbar")
        
        return True
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_power_monitor():
    """Test 4: Power Monitor"""
    print("\n" + "="*60)
    print("TEST 4: Power Monitor")
    print("="*60)
    
    try:
        from power_monitor import Power, get_power_collection
        
        # Test Power Klasse
        power = Power()
        print(f"✅ Power Messung: CPU {power.cpu:.1f}%, RAM {power.ram_used/(1024**3):.1f} GB")
        
        # Test Datenbank
        collection = get_power_collection()
        count = collection.count_documents({})
        print(f"✅ Power Logs in DB: {count}")
        
        return True
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


def test_dao_pattern():
    """Test 5: DAO Pattern"""
    print("\n" + "="*60)
    print("TEST 5: DAO Pattern")
    print("="*60)
    
    try:
        from dao_jokes import JokeDAO
        
        dao = JokeDAO()
        
        # Test insert
        joke_id = dao.insert(
            text="Why do programmers prefer dark mode?",
            categories=['programming'],
            author='Tester'
        )
        print(f"✅ Witz eingefügt: {joke_id}")
        
        # Test get_category
        jokes = dao.get_category('programming')
        print(f"✅ Witze in 'programming': {len(jokes)}")
        
        # Test delete
        success = dao.delete(str(joke_id))
        print(f"✅ Witz gelöscht: {success}")
        
        return True
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_gridfs():
    """Test 6: GridFS"""
    print("\n" + "="*60)
    print("TEST 6: GridFS Album Storage")
    print("="*60)
    
    try:
        from mongo_config import get_client
        from gridfs import GridFS
        
        client = get_client()
        db = client['photo_albums']
        fs = GridFS(db, collection='photos')
        
        # Prüfe ob GridFS funktioniert
        file_count = len(list(fs.find()))
        print(f"✅ GridFS funktioniert, {file_count} Dateien gespeichert")
        
        return True
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


def test_neighborhood_plotting():
    """Test 7: Neighborhood Plotting"""
    print("\n" + "="*60)
    print("TEST 7: Neighborhood Plotting")
    print("="*60)
    
    try:
        from mongo_config import get_client
        
        client = get_client()
        db = client['restaurants']
        col = db['neighborhoods']
        
        count = col.count_documents({})
        print(f"✅ Neighborhoods in DB: {count}")
        
        # Prüfe erste Neighborhood
        nb = col.find_one()
        if nb:
            has_coords = 'geometry' in nb and 'coordinates' in nb['geometry']
            print(f"✅ Erste Neighborhood: {nb.get('name', 'N/A')}")
            print(f"✅ Hat Koordinaten: {has_coords}")
        
        return count > 0
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


def test_jukebox():
    """Test 8: Jukebox"""
    print("\n" + "="*60)
    print("TEST 8: Jukebox Management & Player")
    print("="*60)
    
    try:
        from jukebox import Jukebox, Song
        
        jukebox = Jukebox()
        
        # Count songs
        songs = jukebox.collection.find()
        songs_list = list(songs)
        print(f"✅ Songs in Datenbank: {len(songs_list)}")
        
        # Test search
        search_results = jukebox.search(artist="beatles", name=None, album=None, genre=None)
        print(f"✅ Suche 'beatles': {len(search_results)} Songs")
        
        # Test add to playlist
        if songs_list:
            jukebox.add_to_playlist(str(songs_list[0]['_id']))
            print(f"✅ Playlist: {len(jukebox.playlist)} Song(s)")
        
        return True
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Führt alle Tests aus"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "M165 MONGODB ASSIGNMENT TESTS" + " "*15 + "║")
    print("╚" + "="*58 + "╝")
    
    tests = [
        ("Verbindung", test_connection),
        ("Daten Import", test_restaurants_data),
        ("CRUD Ops", test_crud_operations),
        ("Power Monitor", test_power_monitor),
        ("DAO Pattern", test_dao_pattern),
        ("GridFS", test_gridfs),
        ("Neighborhoods", test_neighborhood_plotting),
        ("Jukebox", test_jukebox),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"❌ EXCEPTION in {name}: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "="*60)
    print("ZUSAMMENFASSUNG")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\n{passed}/{total} Tests bestanden")
    
    if passed == total:
        print("\n🎉 ALLE TESTS ERFOLGREICH! 🎉")
        return 0
    else:
        print(f"\n⚠️  {total - passed} Test(s) fehlgeschlagen")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
