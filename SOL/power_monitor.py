from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime

import psutil
from pymongo import DESCENDING
from pymongo.collection import Collection
from pymongo.errors import ServerSelectionTimeoutError

from mongo_config import get_client


@dataclass
class Power:
    cpu: float
    ram_total: int
    ram_used: int
    timestamp: datetime

    def __init__(
        self,
        cpu: float | None = None,
        ram_total: int | None = None,
        ram_used: int | None = None,
        timestamp: datetime | None = None,
    ) -> None:
        if cpu is None or ram_total is None or ram_used is None or timestamp is None:
            self.cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            self.ram_total = memory.total
            self.ram_used = memory.used
            self.timestamp = datetime.utcnow()
        else:
            self.cpu = cpu
            self.ram_total = ram_total
            self.ram_used = ram_used
            self.timestamp = timestamp

    def to_dict(self) -> dict[str, object]:
        return {
            "cpu": self.cpu,
            "ram_total": self.ram_total,
            "ram_used": self.ram_used,
            "timestamp": self.timestamp,
        }


def get_power_collection() -> Collection:
    client = get_client()
    db = client.get_database("monitoring")
    return db.get_collection("power_logs")


def prune_old_logs(collection: Collection, max_logs: int = 10000) -> None:
    count = collection.count_documents({})
    if count <= max_logs:
        return

    excess = count - max_logs
    oldest = collection.find({}, sort=[("timestamp", DESCENDING)]).skip(max_logs)
    delete_ids = [doc["_id"] for doc in oldest]
    if delete_ids:
        collection.delete_many({"_id": {"$in": delete_ids}})


def record_power_entry(collection: Collection) -> None:
    power_entry = Power()
    collection.insert_one(power_entry.to_dict())
    prune_old_logs(collection)
    print(f"Logged CPU={power_entry.cpu}% RAM used={power_entry.ram_used}/{power_entry.ram_total}")


def main() -> None:
    try:
        collection = get_power_collection()
        print("Power-Monitor startet. Drücke STRG+C zum Beenden.")
        while True:
            record_power_entry(collection)
    except KeyboardInterrupt:
        print("Beendet.")
    except ServerSelectionTimeoutError:
        print("Verbindung zur MongoDB fehlgeschlagen. Bitte Connection-String prüfen.")
    except EnvironmentError as err:
        print(err)


if __name__ == "__main__":
    main()
