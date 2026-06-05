import os
from pathlib import Path
from typing import Iterable

from gridfs import GridFS
from pymongo.errors import ServerSelectionTimeoutError

from mongo_config import get_client


def get_fs() -> GridFS:
    client = get_client()
    db = client.get_database("photo_album")
    return GridFS(db)


def save_photo_to_album(file_path: str, album_name: str) -> None:
    if not os.path.isfile(file_path):
        print("Datei nicht gefunden.")
        return

    fs = get_fs()
    with open(file_path, "rb") as handle:
        file_id = fs.put(
            handle,
            filename=os.path.basename(file_path),
            metadata={"album": album_name, "content_type": "image"},
        )
    print(f"Foto gespeichert. File ID: {file_id}")


def list_albums() -> set[str]:
    fs = get_fs()
    return set(
        file.metadata.get("album", "")
        for file in fs.find({})
        if file.metadata and file.metadata.get("album")
    )


def download_album(album_name: str, output_dir: str) -> None:
    fs = get_fs()
    files = fs.find({"metadata.album": album_name})
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)

    count = 0
    for file in files:
        path = target / file.filename
        with open(path, "wb") as handle:
            handle.write(file.read())
        count += 1
    print(f"{count} Fotos aus Album '{album_name}' heruntergeladen nach {target}")


def main() -> None:
    print("GridFS Fotoalbum")
    print("1) Foto hinzufügen")
    print("2) Alben anzeigen")
    print("3) Fotoalbum herunterladen")
    choice = input("Auswahl: ").strip()
    if choice == "1":
        file_path = input("Pfad zum Bild: ").strip()
        album_name = input("Albumname: ").strip()
        save_photo_to_album(file_path, album_name)
    elif choice == "2":
        albums = list_albums()
        if not albums:
            print("Keine Alben gefunden.")
        else:
            print("Alben:")
            for album in sorted(albums):
                print(f" - {album}")
    elif choice == "3":
        album_name = input("Albumname: ").strip()
        output_dir = input("Ausgabeverzeichnis: ").strip() or "downloads"
        download_album(album_name, output_dir)
    else:
        print("Ungültige Auswahl.")


if __name__ == "__main__":
    try:
        main()
    except ServerSelectionTimeoutError:
        print("Verbindung zur MongoDB fehlgeschlagen. Bitte Connection-String prüfen.")
    except EnvironmentError as err:
        print(err)
