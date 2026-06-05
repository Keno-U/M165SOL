from typing import Any

from pymongo.collection import Collection


class DaoRoom:
    def __init__(self, collection: Collection) -> None:
        self.collection = collection

    def insert(self, document: dict[str, Any]) -> object:
        result = self.collection.insert_one(document)
        return result.inserted_id

    def get(self, query: dict[str, Any]) -> list[dict[str, Any]]:
        return list(self.collection.find(query))

    def update(self, filter_doc: dict[str, Any], update_doc: dict[str, Any]) -> int:
        result = self.collection.update_many(filter_doc, {"$set": update_doc})
        return result.modified_count

    def delete(self, filter_doc: dict[str, Any]) -> int:
        result = self.collection.delete_many(filter_doc)
        return result.deleted_count
