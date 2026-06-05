import os

from pymongo import MongoClient


def get_mongo_uri() -> str:
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        raise EnvironmentError(
            "Die Umgebungsvariable MONGODB_URI ist nicht gesetzt."
        )
    return uri


def get_client() -> MongoClient:
    uri = get_mongo_uri()
    return MongoClient(uri)
