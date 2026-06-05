from __future__ import annotations

import math
from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING
from pymongo.collection import Collection
from pymongo.errors import ServerSelectionTimeoutError

from mongo_config import get_client


def get_restaurants_collection() -> Collection:
    client = get_client()
    db = client.get_database("restaurants")
    return db.get_collection("restaurants")


def list_boroughs(collection: Collection) -> list[str]:
    boroughs = collection.distinct("borough")
    boroughs = [str(b) for b in sorted(set(boroughs)) if b]
    print("\nAlle Stadtbezirke")
    for borough in boroughs:
        print(f" - {borough}")
    return boroughs


def top_three_restaurants(collection: Collection) -> list[dict[str, Any]]:
    pipeline = [
        {"$unwind": "$grades"},
        {"$group": {"_id": "$_id", "name": {"$first": "$name"}, "avgScore": {"$avg": "$grades.score"}}},
        {"$sort": {"avgScore": -1}},
        {"$limit": 3},
    ]
    results = list(collection.aggregate(pipeline))
    print("\nTop 3 Restaurants nach durchschnittlichem Rating")
    for restaurant in results:
        print(f" - {restaurant['name']} (avg score: {restaurant['avgScore']:.2f})")
    return results


def haversine(coord1: tuple[float, float], coord2: tuple[float, float]) -> float:
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


def find_nearest_restaurant(collection: Collection, name: str = "Le Perigord") -> dict[str, Any] | None:
    restaurant = collection.find_one({"name": name})
    if not restaurant:
        print(f"Restaurant '{name}' nicht gefunden.")
        return None

    coord = restaurant.get("address", {}).get("coord")
    if not coord or len(coord) < 2:
        print("Kein gültiger Standort für das Referenzrestaurant vorhanden.")
        return None

    ref_coord = (coord[1], coord[0])
    nearest = None
    nearest_distance = float("inf")

    for other in collection.find({"_id": {"$ne": restaurant["_id"]}, "address.coord": {"$exists": True}}):
        other_coord = other.get("address", {}).get("coord")
        if not other_coord or len(other_coord) < 2:
            continue
        distance = haversine(ref_coord, (other_coord[1], other_coord[0]))
        if distance < nearest_distance:
            nearest = other
            nearest_distance = distance

    if nearest:
        print(f"\nNächstes Restaurant zu '{name}': {nearest.get('name')} ({nearest_distance:.2f} km)")
    else:
        print("Kein nächstes Restaurant gefunden.")

    return nearest


def build_query(name: str | None, cuisine: str | None) -> dict[str, Any]:
    query: dict[str, Any] = {}
    if name:
        query["name"] = {"$regex": name, "$options": "i"}
    if cuisine:
        query["cuisine"] = {"$regex": cuisine, "$options": "i"}
    return query


def search_restaurants(collection: Collection, name: str | None, cuisine: str | None) -> list[dict[str, Any]]:
    query = build_query(name, cuisine)
    results = list(collection.find(query).limit(50))
    if not results:
        print("Keine Restaurants gefunden.")
        return []

    print(f"\nGefundene Restaurants ({len(results)})")
    for idx, restaurant in enumerate(results, start=1):
        print(f"{idx}. {restaurant.get('name', '<ohne name>')} - {restaurant.get('cuisine', '')} - {restaurant.get('borough', '')}")
    return results


def add_rating(collection: Collection, restaurant_id: ObjectId, score: int) -> None:
    rating = {
        "date": datetime.utcnow(),
        "score": score,
    }
    collection.update_one({"_id": restaurant_id}, {"$push": {"grades": rating}})
    print("Bewertung gespeichert.")


def insert_restaurant(collection: Collection) -> None:
    def ask(prompt: str, min_len: int | None = None, exact_len: int | None = None) -> str:
        while True:
            value = input(prompt).strip()
            if exact_len is not None and len(value) != exact_len:
                print(f"Eingabe muss genau {exact_len} Zeichen lang sein.")
            elif min_len is not None and len(value) < min_len:
                print(f"Eingabe muss mindestens {min_len} Zeichen lang sein.")
            else:
                return value

    name = ask("Name: ", min_len=2)
    borough = ask("Borough: ", min_len=2)
    cuisine = ask("Cuisine: ", min_len=2)
    building = input("Hausnummer: ").strip()
    street = ask("Strasse: ", min_len=2)
    zipcode = ask("Postleitzahl: ", exact_len=5)

    document = {
        "name": name,
        "borough": borough,
        "cuisine": cuisine,
        "address": {
            "building": building,
            "street": street,
            "zipcode": zipcode,
        },
        "grades": [],
    }
    result = collection.insert_one(document)
    print(f"Restaurant hinzugefügt. ID: {result.inserted_id}")


def delete_restaurants(collection: Collection) -> None:
    query_text = input("Teil des Restaurantnamens zum Löschen: ").strip()
    if len(query_text) < 2:
        print("Mindestens 2 Zeichen sind erforderlich.")
        return

    results = list(collection.find({"name": {"$regex": query_text, "$options": "i"}}))
    if not results:
        print("Keine Restaurants gefunden.")
        return

    print(f"Gefundene Restaurants: {len(results)}")
    confirm = input("Sollen diese Restaurants gelöscht werden? (j/n): ").strip().lower()
    if confirm != "j":
        print("Löschung abgebrochen.")
        return

    ids = [r["_id"] for r in results]
    result = collection.delete_many({"_id": {"$in": ids}})
    print(f"{result.deleted_count} Restaurants wurden gelöscht.")


def select_restaurant(results: list[dict[str, Any]]) -> ObjectId | None:
    if len(results) == 1:
        return results[0]["_id"]

    while True:
        choice = input("Bitte Nummer des Restaurants wählen: ").strip()
        if not choice.isdigit():
            print("Bitte eine gültige Zahl eingeben.")
            continue
        index = int(choice) - 1
        if 0 <= index < len(results):
            return results[index]["_id"]
        print("Auswahl außerhalb des Bereichs.")


def main() -> None:
    try:
        collection = get_restaurants_collection()
        while True:
            print("\nRestaurant App")
            print("1) Alle Stadtbezirke anzeigen")
            print("2) Top 3 Restaurants nach Rating")
            print("3) Nächstes Restaurant zu 'Le Perigord'")
            print("4) Restaurant suchen")
            print("5) Restaurant bewerten")
            print("6) Restaurant hinzufügen")
            print("7) Restaurant löschen")
            print("0) Beenden")
            choice = input("Auswahl: ").strip()

            if choice == "1":
                list_boroughs(collection)
            elif choice == "2":
                top_three_restaurants(collection)
            elif choice == "3":
                find_nearest_restaurant(collection)
            elif choice == "4":
                name = input("Name (optional): ").strip() or None
                cuisine = input("Cuisine (optional): ").strip() or None
                search_restaurants(collection, name, cuisine)
            elif choice == "5":
                name = input("Name (optional): ").strip() or None
                cuisine = input("Cuisine (optional): ").strip() or None
                results = search_restaurants(collection, name, cuisine)
                if not results:
                    continue
                selected_id = select_restaurant(results)
                if selected_id is None:
                    continue
                score_value = input("Score (0-100): ").strip()
                if not score_value.isdigit():
                    print("Ungültiger Score.")
                    continue
                add_rating(collection, selected_id, int(score_value))
            elif choice == "6":
                insert_restaurant(collection)
            elif choice == "7":
                delete_restaurants(collection)
            elif choice == "0":
                break
            else:
                print("Ungültige Auswahl.")

    except ServerSelectionTimeoutError:
        print("Verbindung zur MongoDB fehlgeschlagen. Bitte Connection-String prüfen.")
    except EnvironmentError as err:
        print(err)


if __name__ == "__main__":
    main()
