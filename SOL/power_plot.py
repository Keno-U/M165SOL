from datetime import datetime

import matplotlib.pyplot as plt
from mongo_config import get_client


def plot_power_logs(max_entries: int = 200) -> None:
    client = get_client()
    collection = client.get_database("monitoring").get_collection("power_logs")
    cursor = collection.find({}, sort=[("timestamp", 1)]).limit(max_entries)
    timestamps = []
    cpu_values = []
    ram_used = []
    ram_total = []

    for doc in cursor:
        timestamps.append(doc["timestamp"])
        cpu_values.append(doc["cpu"])
        ram_used.append(doc["ram_used"] / (1024 ** 3))
        ram_total.append(doc["ram_total"] / (1024 ** 3))

    if not timestamps:
        print("Keine Power-Logs gefunden.")
        return

    plt.figure(figsize=(10, 5))
    plt.plot(timestamps, cpu_values, label="CPU %")
    plt.plot(timestamps, ram_used, label="RAM in Verwendung (GB)")
    plt.plot(timestamps, ram_total, label="RAM total (GB)")
    plt.xlabel("Zeit")
    plt.ylabel("Wert")
    plt.title("Power Log Verlauf")
    plt.legend()
    plt.tight_layout()
    plt.show()


def main() -> None:
    plot_power_logs()


if __name__ == "__main__":
    main()
