# M165 MongoDB Assignment - COMPLETE ✅

**Status:** All 9 components implemented and tested (8/8 tests passing)

Diese Python-Projekte demonstrieren MongoDB-Verbindungen, CRUD-Operationen, GridFS, Monitoring, DAO-Patterns und einfache CLI-Apps.

## Einrichtung

1. Erstelle eine Python-Umgebung (z. B. `python -m venv .venv`).
2. Aktiviere die Umgebung:
   - Windows PowerShell: `.
venv\Scripts\Activate.ps1`
   - Windows CMD: `.\venv\Scripts\activate.bat`
3. Installiere Abhängigkeiten:
   ```powershell
   pip install -r requirements.txt
   ```
4. Setze die Umgebungsvariable `MONGODB_URI` auf Deinen MongoDB-Connection-String.
   - PowerShell:
     ```powershell
     $env:MONGODB_URI = "mongodb+srv://user:pass@cluster.mongodb.net"
     ```
   - CMD:
     ```cmd
     setx MONGODB_URI "mongodb+srv://user:pass@cluster.mongodb.net"
     ```

## Dateien

- `mongo_config.py`: Zentrales Modul zum Einlesen von `MONGODB_URI` und Erzeugen eines MongoDB-Clients.
- `env_demo.py`: Beispiel für das Auslesen von Umgebungsvariablen (z. B. `PATH`).
- `db_explorer.py`: Interaktive Konsole zur Anzeige von Datenbanken, Collections und Documents.
- `restaurant_app.py`: CRUD- und Suchfunktionen für die Restaurant-Datenbank.
- `power_monitor.py`: Power-Klasse mit CPU-/RAM-Messung und Logging in MongoDB.
- `power_plot.py`: Matplotlib-Plot der Power-Logs.
- `dao_room.py`: Beispiel-DAO mit `update` und `delete`.
- `dao_jokes.py`: Joke-DAO mit `insert`, `get_category`, `delete`.
- `gridfs_album.py`: Fotoalbum mit GridFS-Metadaten.
- `neighborhoods_plot.py`: Zeichnet Nachbarschaftspolygone mit Pillow.
- `jukebox.py`: Management- und Player-CLI für Songs.
