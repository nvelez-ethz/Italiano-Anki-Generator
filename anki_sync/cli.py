"""CLI for syncing the Italian Anki deck CSV to Google Drive.

Usage:
    python -m anki_sync.cli add "<deutsch>" "<italiano>"
    python -m anki_sync.cli list
    python -m anki_sync.cli cleanup
    python -m anki_sync.cli show
"""
import argparse
import os
import sys

from anki_sync.csv_logic import add_card, parse_csv
from anki_sync.drive_client import DriveClient

FOLDER_ID = os.environ.get("ANKI_DRIVE_FOLDER_ID", "1BGz_-MiILQJM4Q9mvLBK9nmuyLn4bNAS")
FILENAME = os.environ.get("ANKI_DRIVE_FILENAME", "italienisch_anki.csv")
CREDENTIALS_PATH = os.environ.get(
    "GOOGLE_SERVICE_ACCOUNT_FILE", "credentials/service_account.json"
)


def _client() -> DriveClient:
    json_env = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    if json_env:
        return DriveClient.from_json_string(json_env)
    if not os.path.isfile(CREDENTIALS_PATH):
        print(
            f"Kein Service-Account-Key gefunden (weder $GOOGLE_SERVICE_ACCOUNT_JSON "
            f"noch Datei {CREDENTIALS_PATH}).\nSiehe README.md fuer das Setup.",
            file=sys.stderr,
        )
        sys.exit(2)
    return DriveClient.from_file(CREDENTIALS_PATH)


def cmd_add(args: argparse.Namespace) -> int:
    client = _client()
    files = client.find_files(FOLDER_ID, FILENAME)

    if not files:
        from anki_sync.csv_logic import serialize_csv

        content = serialize_csv([(args.german, args.italian)])
        client.create_text(FOLDER_ID, FILENAME, content)
        print("ADDED (neue Datei angelegt)")
        return 0

    latest = files[0]
    content = client.download_text(latest["id"])
    new_content, was_added = add_card(content, args.german, args.italian)

    if not was_added:
        print("DUPLICATE")
        return 0

    client.update_text(latest["id"], new_content)
    print("ADDED")

    if len(files) > 1:
        print(
            f"Hinweis: {len(files) - 1} alte Duplikat-Datei(en) gefunden, "
            "'cleanup' ausfuehren um sie zu entfernen.",
            file=sys.stderr,
        )
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    client = _client()
    files = client.find_files(FOLDER_ID, FILENAME)
    if not files:
        print("Keine Datei gefunden.")
        return 0
    for i, f in enumerate(files):
        marker = " (neueste)" if i == 0 else ""
        print(f"{f['id']}  {f['modifiedTime']}{marker}")
    return 0


def cmd_cleanup(args: argparse.Namespace) -> int:
    client = _client()
    files = client.find_files(FOLDER_ID, FILENAME)
    if len(files) <= 1:
        print("Nichts zu tun.")
        return 0
    keep, rest = files[0], files[1:]
    for f in rest:
        client.trash_file(f["id"])
    print(f"Behalten: {keep['id']}. In Papierkorb verschoben: {len(rest)}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    client = _client()
    files = client.find_files(FOLDER_ID, FILENAME)
    if not files:
        print("Keine Datei gefunden.")
        return 0
    content = client.download_text(files[0]["id"])
    rows = parse_csv(content)
    for german, italian in rows:
        print(f"{german} -> {italian}")
    print(f"\n{len(rows)} Karten total.", file=sys.stderr)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Neue Karte hinzufuegen (mit Duplikat-Check)")
    p_add.add_argument("german")
    p_add.add_argument("italian")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="Alle passenden Dateien im Ordner auflisten")
    p_list.set_defaults(func=cmd_list)

    p_cleanup = sub.add_parser("cleanup", help="Alte Duplikat-Dateien in den Papierkorb verschieben")
    p_cleanup.set_defaults(func=cmd_cleanup)

    p_show = sub.add_parser("show", help="Aktuellen Deck-Inhalt anzeigen")
    p_show.set_defaults(func=cmd_show)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
