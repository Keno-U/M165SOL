# ODM - Object Document Mapper

## Erklärung der Abkürzung
**ODM** steht für **Object Document Mapper**.

## Funktion von ODM

ODM ist ein Design Pattern und eine Programmiertechnik, die folgende Aufgaben wahrnimmt:

### 1. **Mapping zwischen Objekten und Dokumenten**
- ODM bildet Objekte der Programmiersprache (z.B. Python-Klassen) auf MongoDB-Dokumente (BSON) ab
- Umgekehrt werden MongoDB-Dokumente in Programmierobjekte konvertiert

### 2. **Abstraktion der Datenbankoperationen**
- ODM verbirgt die direkten MongoDB-Operationen
- Entwickler arbeiten mit Objekten statt mit Raw-Queries

### 3. **Datenvalidierung**
- Feldtypen werden überprüft
- Erforderliche Felder werden validiert
- Geschäftslogik-Validierungen können implementiert werden

### 4. **Vereinfachte CRUD-Operationen**
- `insert()`: Objekt in Datenbank speichern
- `find()`: Dokumente abrufen und als Objekte zurückgeben
- `update()`: Objekt aktualisieren
- `delete()`: Objekt löschen

### 5. **Beziehungsverwaltung**
- ODM kann Beziehungen zwischen Objekten/Dokumenten handhaben
- Referenzen und Verschachtelungen werden automatisch verwaltet

## Beispiele für ODM-Frameworks
- **Python**: Mongoengine, Pymongo (mit DAO-Pattern)
- **C#**: MongoDB.Entities, BsonDocument
- **Node.js**: Mongoose

## Vorteil gegenüber direkter MongoDB-Nutzung
- Bessere Lesbarkeit des Codes
- Wiederverwendbarkeit durch Klassen-Definitionen
- Weniger fehleranfällig durch Typensicherheit
- Konsistenz in der Datenbankstruktur
