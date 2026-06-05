from typing import Any

from pymongo import MongoClient
from pymongo.collection import Collection
from bson import ObjectId

from mongo_config import get_client


class JokeDAO:
    def __init__(self, client: MongoClient | None = None) -> None:
        self.client = client or get_client()
        self.db = self.client.get_database("jokes_db")
        self.collection = self.db.get_collection("jokes")

    def insert(self, text: str, categories: list[str], author: str) -> ObjectId:
        document: dict[str, Any] = {
            "text": text,
            "category": categories,
            "author": author,
            "created_at": __import__("datetime").datetime.utcnow(),
        }
        result = self.collection.insert_one(document)
        return result.inserted_id

    def get_category(self, category: str) -> list[dict[str, Any]]:
        query = {"category": {"$in": [category]}}
        return list(self.collection.find(query))

    def delete(self, joke_id: str) -> int:
        if not ObjectId.is_valid(joke_id):
            return 0
        result = self.collection.delete_one({"_id": ObjectId(joke_id)})
        return result.deleted_count
