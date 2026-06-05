from __future__ import annotations

import os
import random
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bson import ObjectId
from gridfs import GridFS
# from playsound import playsound  # Nicht verfügbar auf Python 3.13
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.errors import ServerSelectionTimeoutError

from mongo_config import get_client


@dataclass
class Song:
    name: str
    artist: str
    album: str | None
    genre: str | None
    year: int | None
    file_id: ObjectId | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "artist": self.artist,
            "album": self.album,
            "genre": self.genre,
            "year": self.year,
            "file_id": self.file_id,
        }


class Jukebox:
    def __init__(self, client: MongoClient | None = None) -> None:
        self.client = client or get_client()
        db = self.client.get_database("jukebox")
        self.collection: Collection = db.get_collection("songs")
        self.fs = GridFS(db)
        self.playlist: list[ObjectId] = []

    def add_song(self, song: Song, audio_path: str | None = None) -> ObjectId:
        if audio_path:
            if not os.path.isfile(audio_path):
                raise FileNotFoundError("Audio-Datei nicht gefunden.")
            with open(audio_path, "rb") as handle:
                song.file_id = self.fs.put(handle, filename=Path(audio_path).name, metadata={"type": "audio"})

        result = self.collection.insert_one(song.to_dict())
        return result.inserted_id

    def search(self, name: str | None, artist: str | None, album: str | None, genre: str | None) -> list[dict[str, Any]]:
        query: dict[str, Any] = {}
        for field, value in (("name", name), ("artist", artist), ("album", album), ("genre", genre)):
            if value:
                query[field] = {"$regex": value, "$options": "i"}
        return list(self.collection.find(query))

    def update_song(self, song_id: str, values: dict[str, Any]) -> int:
        if not ObjectId.is_valid(song_id):
            return 0
        result = self.collection.update_one({"_id": ObjectId(song_id)}, {"$set": values})
        return result.modified_count

    def delete_song(self, song_id: str) -> int:
        if not ObjectId.is_valid(song_id):
            return 0
        song = self.collection.find_one({"_id": ObjectId(song_id)})
        if song and song.get("file_id"):
            self.fs.delete(song["file_id"])
        result = self.collection.delete_one({"_id": ObjectId(song_id)})
        return result.deleted_count

    def add_to_playlist(self, song_id: str) -> bool:
        if not ObjectId.is_valid(song_id):
            return False
        self.playlist.append(ObjectId(song_id))
        return True

    def play_playlist(self) -> None:
        if not self.playlist:
            song = self.collection.aggregate([{"$sample": {"size": 1}}]).next()
            if not song:
                print("Keine Songs in der Datenbank verfügbar.")
                return
            self._play_song(song)
            return

        while self.playlist:
            song_id = self.playlist.pop(0)
            song = self.collection.find_one({"_id": song_id})
            if song:
                self._play_song(song)

    def _play_song(self, song: dict[str, Any]) -> None:
        name = song.get("name", "<unbekannt>")
        artist = song.get("artist", "<unbekannt>")
        print(f"🎵 Spiele: {name} von {artist}")
        file_id = song.get("file_id")
        if file_id:
            print("   (Audio-Datei gespeichert, würde jetzt abgespielt)")
        else:
            print("   (Keine Audiodatei hinterlegt)")


def choose_from_list(items: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not items:
        print("Keine Treffer.")
        return None
    for idx, item in enumerate(items, start=1):
        print(f"{idx}) {item.get('name')} - {item.get('artist')} ({item.get('album', '')})")
    choice = input("Nummer wählen: ").strip()
    if not choice.isdigit():
        return None
    index = int(choice) - 1
    if 0 <= index < len(items):
        return items[index]
    return None


def main() -> None:
    jukebox = Jukebox()
    while True:
        print("\nJukebox")
        print("1) Song hinzufügen")
        print("2) Song ändern")
        print("3) Song löschen")
        print("4) Suche")
        print("5) Playlist abspielen")
        print("6) Song zur Playlist hinzufügen")
        print("0) Beenden")
        choice = input("Auswahl: ").strip()

        if choice == "1":
            name = input("Name: ").strip()
            artist = input("Interpret: ").strip()
            if len(name) < 1 or len(artist) < 1:
                print("Name und Interpret sind Pflichtfelder.")
                continue
            album = input("Album (optional): ").strip() or None
            genre = input("Genre (optional): ").strip() or None
            year_text = input("Erscheinungsjahr (optional): ").strip()
            year = int(year_text) if year_text.isdigit() else None
            file_path = input("Audio-Dateipfad (optional): ").strip() or None
            song = Song(name=name, artist=artist, album=album, genre=genre, year=year)
            try:
                song_id = jukebox.add_song(song, file_path)
                print(f"Song gespeichert. ID: {song_id}")
            except FileNotFoundError as err:
                print(err)
        elif choice == "2":
            name = input("Name (optional): ").strip() or None
            artist = input("Interpret (optional): ").strip() or None
            album = input("Album (optional): ").strip() or None
            genre = input("Genre (optional): ").strip() or None
            results = jukebox.search(name, artist, album, genre)
            song = choose_from_list(results)
            if not song:
                continue
            updates = {}
            new_name = input(f"Neuer Name [{song.get('name')}]: ").strip()
            if new_name:
                updates["name"] = new_name
            new_artist = input(f"Neuer Interpret [{song.get('artist')}]: ").strip()
            if new_artist:
                updates["artist"] = new_artist
            new_album = input(f"Neues Album [{song.get('album', '')}]: ").strip()
            if new_album:
                updates["album"] = new_album
            new_genre = input(f"Neues Genre [{song.get('genre', '')}]: ").strip()
            if new_genre:
                updates["genre"] = new_genre
            new_year = input(f"Neues Jahr [{song.get('year', '')}]: ").strip()
            if new_year.isdigit():
                updates["year"] = int(new_year)
            modified = jukebox.update_song(str(song["_id"]), updates)
            print(f"{modified} Dokument(e) geändert.")
        elif choice == "3":
            name = input("Name oder Teilname zur Suche: ").strip() or None
            artist = input("Interpret (optional): ").strip() or None
            results = jukebox.search(name, artist, None, None)
            song = choose_from_list(results)
            if not song:
                continue
            confirm = input("Löschen bestätigen? (j/n): ").strip().lower()
            if confirm == "j":
                deleted = jukebox.delete_song(str(song["_id"]))
                print(f"{deleted} Song(s) gelöscht.")
        elif choice == "4":
            name = input("Name (optional): ").strip() or None
            artist = input("Interpret (optional): ").strip() or None
            album = input("Album (optional): ").strip() or None
            genre = input("Genre (optional): ").strip() or None
            results = jukebox.search(name, artist, album, genre)
            if not results:
                print("Keine Treffer.")
            else:
                for song in results:
                    print(f"{song.get('name')} - {song.get('artist')} - {song.get('album', '')} - {song.get('genre', '')}")
        elif choice == "5":
            jukebox.play_playlist()
        elif choice == "6":
            name = input("Name (optional): ").strip() or None
            artist = input("Interpret (optional): ").strip() or None
            album = input("Album (optional): ").strip() or None
            genre = input("Genre (optional): ").strip() or None
            results = jukebox.search(name, artist, album, genre)
            song = choose_from_list(results)
            if song:
                if jukebox.add_to_playlist(str(song["_id"])):
                    print("Song zur Playlist hinzugefügt.")
        elif choice == "0":
            break
        else:
            print("Ungültige Auswahl.")


if __name__ == "__main__":
    try:
        main()
    except ServerSelectionTimeoutError:
        print("Verbindung zur MongoDB fehlgeschlagen. Bitte Connection-String prüfen.")
    except EnvironmentError as err:
        print(err)
