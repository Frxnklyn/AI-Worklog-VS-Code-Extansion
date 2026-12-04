# AI Worklog – VS Code Extension

**Version 0.1.0 / Preview** · Windows x64 · lokaler Copilot-Harness

Lokale Erfassung der Copilot-Auftragslaufzeit, Aufgabenverwaltung und Buchungsvorschläge. Keine SQL-Datenbank, kein Worklog-Webserver, keine externe Worklog-API und keine Python-/Node-Installation für Anwender. Die Copilot-Modellkommunikation ist davon unabhängig.

## Installation

1. Laufende Copilot-Aufträge beenden. In VS Code `Extensions → … → Install from VSIX…` wählen, die Datei `ai-worklog-0.1.0-win32-x64.vsix` installieren. Bei Bedarf VS Code neu laden. Windows x64 und ein aktueller VS Code mit lokalem Copilot-Session-Target sind erforderlich. Workspace-Vertrauen und Unternehmensrichtlinien beachten.
2. Die Extension aktiviert sich automatisch. Bei einer erkannten alten portablen Worklog-Installation erscheint eine einmalige Sicherheitsabfrage: „Übernehmen“. Nur bestätigen, wenn alte Chats beendet sind. Die alte Hook-Datei wird außerhalb des Hook-Verzeichnisses gesichert und am selben Pfad ersetzt; bestehende CSV-Daten bleiben erhalten.
3. In der Activity Bar das Uhr-Symbol wählen und Dashboard öffnen. Alternativ `Strg+Shift+P` → `AI Worklog: Dashboard öffnen`.
4. Neuen lokalen Copilot-Chat starten, `/hooks` prüfen, einen kleinen Testauftrag senden und Dashboard sowie Diagnose kontrollieren. Die Anzeige „Hooks registriert“ bestätigt nur die Registrierung, nicht die tatsächliche Ausführung. Wenn erforderlich, Sitzung/VS Code neu starten.
5. Unter „Buchungen“ eine Buchungsposition anlegen, unter „Aufgaben“ passende Aufgaben und fachliche Markdown-Definitionen pflegen. Neue Copilot-Sessions bekommen den aktualisierten Katalog. Automatische Zuordnung durch das Modell ist nicht garantiert; bei fehlender Zuordnung im Dashboard nachpflegen.

## Nutzung

- Datumsauswahl im Dashboard für vergangene Tage; Tages-KPIs, Gruppen nach technischer Task-ID, einzelne Aktivitäten, Start-/Endzeit, Ergebnis, Zuordnung.
- Statusleiste und Sidebar werden regelmäßig aktualisiert. Buchungsübersicht gruppiert nach Buchungs-ID und kann als CSV exportiert werden. Task-/Buchungssummen können sich überschneiden. Die Gesamtdauer ist die Vereinigung der gültigen Intervalle. Unvollständige Aktivitäten zählen nicht als gemessene Zeit.
- `AI Worklog: Diagnose`: Output-Kanal mit registriertem Pfad und aktuellen Hook-Ereignissen. Kein vollständiger Prompt wird gespeichert. Tätigkeitsbeschreibungen können vertrauliche Informationen enthalten und sollten vor Weitergabe geprüft werden.
- `AI Worklog: Tracking pausieren` / `… fortsetzen`: globale Erfassung pausieren bzw. aktivieren. Wenn während einer laufenden Aktivität pausiert wird, kann deren Abschluss fehlen; möglichst vorher Aufträge beenden.
- **Vor Deaktivierung oder Deinstallation** `AI Worklog: Hooks entfernen (vor Deinstallation)` ausführen. Die globalen Hooks liegen außerhalb des Extension-Ordners und VS Code bietet keinen verlässlichen Uninstall-Callback für sämtliche Fälle. Die Engine bleibt absichtlich im stabilen lokalen Verzeichnis und die Daten werden nicht gelöscht. Alternativ bei bereits entfernter Extension nur die als eigene erkannte `ai-worklog-portable.json` entfernen (Eigentümer `ai-worklog-extension-v1`). Nicht andere Hooks löschen. Vorher Copilot-Sessions beenden.

## Daten

```text
%USERPROFILE%/AI-Worklog/
  daily/YYYY-MM-DD.csv       # bestehende Spalten + Katalog-/Buchungszuordnung
  tasks/tasks.csv            # task_id, task_name, project, booking_id, active, context_file
  bookings/bookings.csv      # booking_id, booking_number, booking_text, active
  definitions/<task_id>.md   # fachliche Abgrenzung
  sessions/*.json            # Laufzeitstatus
  logs/YYYY-MM-DD.log        # technische Ereignisse
  exports/YYYY-MM-DD-bookings.csv
  backups/                   # alte Hook-Registrierung bei Migration
```

Die Engine befindet sich nach Setup unter `%LOCALAPPDATA%/AI-Worklog-Extension/engine/` mit inhaltsbezogenem Dateinamen. Die Hook-Registrierung verwendet `%USERPROFILE%/.copilot/hooks/ai-worklog-portable.json` bzw. `COPILOT_HOME/hooks`. Die bestehende globale Copilot-Instructions-Datei wird nicht verändert. Der Hook `sessionStart` liefert ergänzenden Kontext, `userPromptSubmitted` startet, `agentStop` beendet und `sessionEnd` markiert unvollständige Aktivitäten. Copilot ergänzt Metadaten über die Engine-CLI. Toolfreigaben werden nicht umgangen. Neue Chats sind für aktualisierten Katalog bzw. Hook-Änderungen erforderlich.

CSV-Dateien sind UTF-8 mit BOM und Semikolon. Vorhandene Tagesdateien werden gelesen und beim Schreiben um fehlende neue Spalten erweitert; der ursprüngliche Aktivitätsdatensatz wird nicht dupliziert. Historische Buchungstexte sind als Momentaufnahme gespeichert; Änderungen am Katalog wirken nicht automatisch rückwirkend. Das ursprüngliche portable Worklog und die neue Extension dürfen nicht parallel schreiben: deren Sperrimplementierungen sind nicht dieselben. Keine direkten CSV-Bearbeitungen während aktiver Aufträge; die Engine serialisiert ihre eigenen Schreibzugriffe mit OS-Dateisperren und ersetzt CSV-Dateien über temporäre Dateien. Wenn Excel einen Schreibzugriff blockiert, schließen und Diagnose prüfen. Backups der Daten vor größeren Änderungen empfohlen.

## Repository / Entwicklung

```text
engine/          Go-Engine, plattformabhängige Dateisperren
extension/       VS Code Extension (JavaScript), Webview und Manifest
scripts/         Build und VSIX-Paketierung
 tests/          Engine-Integrationstests und Auswertungslogik
```

Die Engine wurde als native EXE neu implementiert, statt Python einzubetten. Go wird nur beim Build benötigt; die Extension hat keine npm-Laufzeitabhängigkeiten. Die Engine ist unabhängig von der IDE, eine spätere PhpStorm-Anbindung ist möglich.

Voraussetzungen für Entwickler: Go 1.23 oder neuer, Python 3 für das lokale Paketierungsskript und Integrationstests, Node.js für JS-Tests. Für reguläre Releases aktuelle unterstützte Go-Version verwenden und Windows-Integrationstests ausführen.

```bash
python scripts/build.py
python tests/test_engine.py
node tests/test_extension.js
```

`build.py` kompiliert Windows x64 und erzeugt eine lokal installierbare VSIX mit OPC-Manifest. Optional kann auf einem Entwicklungsrechner mit npm-Zugriff `npx @vscode/vsce package --no-dependencies --target win32-x64 --allow-missing-repository --skip-license` im `extension/`-Ordner verwendet werden (zuvor Engine bauen und README dort ablegen). Der bereitgestellte VSIX wurde ohne vsce von einem eigenen Paketierungsskript erzeugt, da npm-Zugriff nicht verfügbar war.

Die VSIX-Datei als GitHub Release Asset ablegen, nicht in der regulären Git-Historie. Publisher `ai-worklog-local` vor einer Marketplace-Veröffentlichung prüfen/anpassen. Lizenz für eigenen Code noch nicht festgelegt. Die Go-Runtime-Lizenz ist mitgeliefert. Keine persönlichen Worklog-Daten, CSV-Dateien, Logs, Zugangsdaten oder individuellen Instructions ins Repository einchecken.

## Teststatus / Grenzen

- Native Windows x64 EXE erfolgreich cross-kompiliert; Linux-Version der Engine mit simulierten Hook-Ereignissen getestet.
- Tests: alte CSV, Katalog, Annotation, doppelte Stop-Ereignisse, manuelle Zuordnung, 16 parallele Aktivitäten, Mitternacht, unvollständige Aktivitäten, Pause, Resume, ungültige IDs, Zeitüberschneidungen und CSV-Escaping.
- **Nicht getestet:** VSIX-Installation und echter Copilot-Lifecycle unter Windows, Windows-Dateisperren/Antivirus/Unternehmensrichtlinien, UI in echter VS-Code-Webview. Paket ist daher Preview, kein Produktionsrelease.
- Funktioniert nur für lokal unterstützte Copilot-Hooks. Keine zuverlässige menschliche Arbeitszeit, keine automatische Kundenabrechnung, keine automatische Erfassung manueller Arbeit. Die Zuordnung hängt von Modellverhalten und Katalogqualität ab.
- Erste Version mit Tagesauswahl, nicht mit gesonderter Wochen-/Monatsansicht oder Timeline. Keine manuelle Arbeitszeiterfassung, kein PhpStorm-Plugin.

Technische Referenz: https://code.visualstudio.com/docs/agent-customization/hooks und https://code.visualstudio.com/api/references/activation-events
