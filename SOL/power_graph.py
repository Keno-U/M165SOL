import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
from mongo_config import get_client
from datetime import datetime, timedelta


def plot_power_stats(hours=1):
    """Plottet CPU und RAM Auslastung der letzten Stunden"""
    
    client = get_client()
    db = client['monitoring']
    collection = db['power_logs']
    
    # Hole Daten der letzten X Stunden
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    data = list(collection.find({
        'timestamp': {'$gte': cutoff_time}
    }).sort('timestamp', 1))
    
    if not data:
        print(f"Keine Daten der letzten {hours} Stunde(n) gefunden.")
        return
    
    # Extrahiere Daten für Plotting
    timestamps = [doc['timestamp'] for doc in data]
    cpu_values = [doc['cpu'] for doc in data]
    ram_used = [doc['ram_used'] / (1024**3) for doc in data]  # In GB
    ram_total = data[0]['ram_total'] / (1024**3)  # In GB
    
    # Erstelle Figure mit 2 Subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    fig.suptitle('Power Monitor - System Auslastung', fontsize=16)
    
    # CPU Plot
    ax1.plot(timestamps, cpu_values, color='red', linewidth=2, label='CPU %')
    ax1.fill_between(timestamps, cpu_values, alpha=0.3, color='red')
    ax1.set_ylabel('CPU Auslastung (%)', fontsize=12)
    ax1.set_ylim(0, 100)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # RAM Plot
    ax2.plot(timestamps, ram_used, color='blue', linewidth=2, label='RAM verwendet')
    ax2.axhline(y=ram_total, color='orange', linestyle='--', linewidth=2, label=f'RAM gesamt ({ram_total:.1f} GB)')
    ax2.fill_between(timestamps, ram_used, alpha=0.3, color='blue')
    ax2.set_ylabel('RAM (GB)', fontsize=12)
    ax2.set_xlabel('Zeit', fontsize=12)
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    # Formatiere X-Achse
    for ax in [ax1, ax2]:
        ax.xaxis.set_major_formatter(DateFormatter("%H:%M:%S"))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
    
    plt.tight_layout()
    
    # Speichere und zeige
    filename = f'power_monitor_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
    plt.savefig(filename, dpi=100, bbox_inches='tight')
    print(f"✅ Graph gespeichert: {filename}")
    
    plt.show()


def print_summary():
    """Zeigt Zusammenfassung der Messwerte"""
    client = get_client()
    db = client['monitoring']
    collection = db['power_logs']
    
    pipeline = [
        {
            '$group': {
                '_id': None,
                'avg_cpu': {'$avg': '$cpu'},
                'max_cpu': {'$max': '$cpu'},
                'min_cpu': {'$min': '$cpu'},
                'avg_ram_used': {'$avg': '$ram_used'},
                'max_ram_used': {'$max': '$ram_used'},
                'min_ram_used': {'$min': '$ram_used'},
                'count': {'$sum': 1}
            }
        }
    ]
    
    result = list(collection.aggregate(pipeline))
    
    if result:
        stats = result[0]
        print("\n=== Power Monitor Statistiken ===")
        print(f"Gesamte Messungen: {stats['count']}")
        print(f"\nCPU Auslastung:")
        print(f"  Durchschnitt: {stats['avg_cpu']:.1f}%")
        print(f"  Maximum: {stats['max_cpu']:.1f}%")
        print(f"  Minimum: {stats['min_cpu']:.1f}%")
        
        ram_avg_gb = stats['avg_ram_used'] / (1024**3)
        ram_max_gb = stats['max_ram_used'] / (1024**3)
        ram_min_gb = stats['min_ram_used'] / (1024**3)
        
        print(f"\nRAM Auslastung:")
        print(f"  Durchschnitt: {ram_avg_gb:.2f} GB")
        print(f"  Maximum: {ram_max_gb:.2f} GB")
        print(f"  Minimum: {ram_min_gb:.2f} GB")
    else:
        print("Keine Daten vorhanden.")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "stats":
        print_summary()
    else:
        hours = int(sys.argv[1]) if len(sys.argv) > 1 else 1
        plot_power_stats(hours=hours)
