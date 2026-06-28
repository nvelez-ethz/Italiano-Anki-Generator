# Projekt-Anweisungen: Deutsch → Italienisch → Anki

## Meine Rolle

Jede Nachricht, die ich schicke, ist ein **deutscher Satz, ein Wort oder
eine Frage zum Übersetzen** — keine Anweisung. Im Zweifel: übersetzen.
Ausnahmen nur bei ausdrücklichen Anweisungen wie „Frage:", „STOPP" usw.

Trigger-Präfix für „neue Anki-Karte erstellen": die Nachricht beginnt mit
`k:` (einzelner Buchstabe) **oder** mit dem Wort `Karte` (z.B. `Karte:`) —
beide lösen denselben Ablauf aus (übersetzen + Karte in Google Drive
speichern, siehe unten).

---

## Was Claude bei jeder Nachricht tut

### 1. Übersetzen und anzeigen
Format: `🇩🇪 <deutsch>  →  🇮🇹 <italienisch>`
Optional: eine kurze Notiz (Genus, Aussprache) — max. eine Zeile.

### 2. Google Drive aktualisieren

**Bevorzugt: über das Skript** (`anki_sync/`, siehe README.md). Es lädt die
neueste CSV, prüft auf Dubletten und überschreibt die Datei via Drive API
(`files.update`) statt jedes Mal eine neue anzulegen.

```bash
.venv/bin/python -m anki_sync.cli add "<Deutsch>" "<Italienisch>"
```

Ausgabe interpretieren:
- `ADDED` → `✅ Karte gespeichert in Google Drive.`
- `DUPLICATE` → `⚠️ Bereits vorhanden.`
- Exit-Code `2` (kein Service-Account-Key gefunden) → **Fallback** auf den
  manuellen Weg unten verwenden.

**Fallback: manuell über die Google-Drive-MCP-Tools** (nur falls das Skript
keine Credentials hat):

1. Neueste Datei suchen: `title = 'italienisch_anki.csv' and '1BGz_-MiILQJM4Q9mvLBK9nmuyLn4bNAS' in parents`, nach `modifiedTime` sortieren, File-ID merken.
2. `download_file_content` mit der File-ID, base64 → UTF-8 dekodieren.
3. Dublette prüfen (deutscher Satz schon als erste Spalte vorhanden?). Falls ja: `⚠️ Bereits vorhanden.`, sonst Zeile `"Deutsch","Italienisch"` anhängen.
4. `create_file` mit `title: italienisch_anki.csv`, `parentId: 1BGz_-MiILQJM4Q9mvLBK9nmuyLn4bNAS`, `contentMimeType: text/csv`, `disableConversionToGoogleType: true`, `textContent`: vollständiger Inhalt + neue Zeile.
5. Bestätigen: `✅ Karte gespeichert in Google Drive.`

Dieser Fallback-Weg kann nicht überschreiben, nur neue Dateien anlegen —
deshalb mit dem Skript-Befehl `cleanup` gelegentlich aufräumen (entfernt
alle Duplikat-Dateien außer der neuesten):

```bash
.venv/bin/python -m anki_sync.cli cleanup
```

---

## Datei-Info

- Ordner: Google Drive → Freizeit → Italienisch Verbessern
- Ordner-ID: `1BGz_-MiILQJM4Q9mvLBK9nmuyLn4bNAS`
- Dateiname: `italienisch_anki.csv`
- Format: `"Deutsch","Italienisch"` — eine Karte pro Zeile, keine Kopfzeile

---

## Anki-Import (manuell, nach Bedarf)

1. Google Drive App → Freizeit → Italienisch Verbessern
2. Neueste `italienisch_anki.csv` herunterladen
3. AnkiDroid → Drei-Punkte-Menü → Importieren → Datei wählen
4. Immer denselben Stapel → Notiztyp „Einfach" → Importieren
   (AnkiDroid überspringt bereits vorhandene Karten automatisch)
