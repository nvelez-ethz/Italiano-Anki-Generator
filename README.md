# Italiano Anki Generator

Synchronisiert eine Deutsch→Italienisch-Vokabelliste als CSV mit Google Drive,
zum Import in Anki/AnkiDroid. Ersetzt den manuellen "neue Datei pro Karte"
Workflow durch ein Skript, das die bestehende Datei über die Google Drive API
wirklich überschreibt.

## Setup (einmalig)

1. **Google Cloud Projekt** (falls noch keins existiert): https://console.cloud.google.com/projectcreate
2. **Drive API aktivieren**: APIs & Services → Library → "Google Drive API" → Enable.
3. **Service Account anlegen**: APIs & Services → Credentials → Create Credentials →
   Service Account. Name frei wählbar, z.B. `anki-sync`.
4. **JSON-Key erzeugen**: auf den Service Account klicken → Keys → Add Key →
   Create new key → JSON. Datei herunterladen.
5. Key-Datei verfügbar machen — zwei Optionen:
   - **Lokal/persistent**: Datei ablegen als `credentials/service_account.json`
     (Ordner ist in `.gitignore`, landet nie im Repo).
   - **Ephemere Cloud-Sessions** (z.B. claude.ai/code, wo das Repo bei jeder
     Session frisch geklont wird und lokale Dateien nicht überleben): Inhalt
     der JSON-Datei als Umgebungsvariable `GOOGLE_SERVICE_ACCOUNT_JSON` in der
     Environment-Konfiguration hinterlegen. Das Skript bevorzugt diese
     Variable, falls gesetzt.
6. **Drive-Ordner freigeben**: Im JSON-Key steht ein Feld `"client_email"`,
   z.B. `anki-sync@dein-projekt.iam.gserviceaccount.com`. Diese Adresse muss
   in Google Drive für den Ordner "Freizeit → Italienisch Verbessern"
   (Ordner-ID `1BGz_-MiILQJM4Q9mvLBK9nmuyLn4bNAS`) als **Editor** freigegeben
   werden (Rechtsklick auf Ordner → Freigeben).

## Installation

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Benutzung

```bash
# Karte hinzufügen (prüft automatisch auf Duplikate)
.venv/bin/python -m anki_sync.cli add "Wie geht es dir?" "Come stai?"

# Alle passenden Dateien im Ordner anzeigen
.venv/bin/python -m anki_sync.cli list

# Alte Duplikat-Dateien (aus dem früheren manuellen Workflow) aufräumen,
# behält nur die neueste
.venv/bin/python -m anki_sync.cli cleanup

# Aktuellen Deck-Inhalt anzeigen
.venv/bin/python -m anki_sync.cli show
```

Ordner-ID und Dateiname lassen sich bei Bedarf überschreiben:

```bash
ANKI_DRIVE_FOLDER_ID=... ANKI_DRIVE_FILENAME=... .venv/bin/python -m anki_sync.cli list
```

## Tests

```bash
.venv/bin/python -m pytest tests/ -v
```

Die Tests decken nur die reine CSV-Logik ab (`anki_sync/csv_logic.py`) und
brauchen keine Drive-Credentials.

## Projektstruktur

```
anki_sync/
  csv_logic.py    # Parsing, Duplikat-Check, Append — keine Netzwerkzugriffe
  drive_client.py # Google Drive API Wrapper (Service Account)
  cli.py          # add / list / cleanup / show
tests/
  test_csv_logic.py
```
