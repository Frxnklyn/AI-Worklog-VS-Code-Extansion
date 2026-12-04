# AI Worklog – VS Code Extension

**Lokale Tätigkeitsdokumentation und Buchungsvorbereitung für GitHub Copilot.**

AI Worklog erfasst die Bearbeitungsdauer von Copilot-Aufträgen, dokumentiert Tätigkeiten und Ergebnisse und ordnet sie Aufgaben sowie definierten Buchungspositionen zu. Das Dashboard in VS Code fasst die Aktivitäten projekt- und chatübergreifend zusammen.

`0.1.0 Preview` · `Windows x64` · `Lokale CSV-Speicherung`

## Installation aus dem Repository

### Voraussetzungen

- Windows x64 und aktuelles VS Code (mindestens 1.100, mit Unterstützung für lokale Copilot-Agent-Hooks).
- GitHub Copilot mit lokalem Copilot-Session-Target und aktivierten bzw. erlaubten Hooks.
- Für den einmaligen Build aus dem Quellcode: Git, Go ab 1.23 und Python 3.

### 1. Repository klonen und Extension bauen

Im PowerShell-Terminal ausführen:

```powershell
git clone https://github.com/Frxnklyn/AI-Worklog-VS-Code-Extansion.git
cd AI-Worklog-VS-Code-Extansion
python scripts/build.py
```

Das Build-Skript kompiliert die Worklog Engine und erzeugt das Installationspaket im Verzeichnis `dist/`.

### 2. Extension installieren

Laufende Copilot-Aufträge vorher beenden. Im selben Terminal ausführen:

```powershell
code --install-extension .\dist\ai-worklog-0.1.0-win32-x64.vsix
```

Alternativ in VS Code unter **Extensions → … → Install from VSIX…** die erzeugte VSIX auswählen. Bei Bedarf VS Code neu laden.

### 3. Einrichtung und erster Start

1. Die Extension richtet die lokale Engine, die Datenverzeichnisse und ihre globalen Copilot-Hooks automatisch ein.
2. Falls eine ältere portable Worklog-Installation erkannt wird, die Übernahme nach Beendigung aller alten Chats bestätigen. Vorhandene CSV-Daten bleiben erhalten; fremde Hooks und persönliche Instructions werden nicht überschrieben.
3. Das Worklog-Uhrsymbol in der Activity Bar wählen oder über `Strg+Shift+P` den Befehl `AI Worklog: Dashboard öffnen` ausführen.
4. Einen neuen lokalen Copilot-Chat starten und `/hooks` prüfen. Einen kleinen Testauftrag senden und danach Dashboard sowie `AI Worklog: Diagnose` kontrollieren.

Für die Nutzung der fertigen VSIX sind weder Go noch Python oder Node.js erforderlich. Es gibt keinen zusätzlichen Server und keine Datenbank.

> Sobald eine fertige VSIX als [GitHub Release](https://github.com/Frxnklyn/AI-Worklog-VS-Code-Extansion/releases) bereitgestellt wird, kann sie direkt installiert werden. Dann entfällt der lokale Build.

## Funktionen

| Funktion | Beschreibung |
| --- | --- |
| Automatische Erfassung | Start, Ende und Dauer eines Copilot-Auftrags über globale Hooks erfassen. |
| Tätigkeitsdokumentation | Copilot ergänzt Aufgabenname, Tätigkeitsart, Beschreibung und Ergebnis. |
| Aufgabenidentifikation | Jira-Ticketnummern oder lokale Aufgaben-IDs verwenden. |
| Parallele Chats | Aktivitäten mehrerer lokaler Sessions und Projekte in einer gemeinsamen Tagesdatei erfassen. |
| Tagesdashboard | Aufgaben gruppieren, einzelne Aktivitäten öffnen und vergangene Tage auswählen. |
| Zeitberechnung | Überschneidungen bei der Tagesgesamtdauer nicht doppelt zählen; unvollständige Aktivitäten ohne gültiges Ende nicht als gemessene Zeit werten. |
| Aufgabenkatalog | Aufgaben und fachliche Markdown-Definitionen anlegen, bearbeiten und deaktivieren. |
| Buchungskatalog | Buchungsnummern und Buchungstexte pflegen. |
| KI-Zuordnung | Copilot kann passende aktive Katalogaufgaben anhand des fachlichen Kontexts auswählen. |
| Manuelle Korrektur | Aufgabenzuordnungen im Dashboard ändern oder entfernen. |
| Buchungsübersicht | Zeiten nach Buchungsposition gruppieren, Buchungstexte kopieren und Vorschläge als CSV exportieren. |
| Statusleiste und Diagnose | Tageszeit anzeigen, Tracking pausieren/fortsetzen, Hook-Registrierung und Logs prüfen. |

## Wie funktioniert AI Worklog?

Die Hooks erfassen die Zeit unabhängig vom Modell. Copilot soll vor Abschluss einer relevanten Bearbeitung die fachlichen Metadaten über die lokale Engine ergänzen.

```mermaid
flowchart TD
    A[Neuer lokaler Copilot-Chat] --> B[SessionStart: Worklog-Kontext und Aufgabenkatalog laden]
    B --> C[Benutzer sendet Auftrag]
    C --> D[UserPromptSubmitted: Startzeit und Session erfassen]
    D --> E[Copilot bearbeitet den Auftrag]
    E --> F{Metadaten übermittelt?}
    F -- Ja --> G[Tätigkeit, Ergebnis und optionale Katalogaufgabe speichern]
    F -- Nein --> H[Aktivität ohne vollständige Metadaten]
    G --> I[AgentStop: Endzeit erfassen]
    H --> I
    E -. Session endet ohne Abschluss .-> J[SessionEnd: Aktivität als unvollständig markieren]
    I --> K[Lokale Tages-CSV aktualisieren]
    J --> K
    K --> L[Dashboard und Statusleiste aktualisieren]
    K --> M[Buchungsübersicht und CSV-Export]
    L -. Nächster Auftrag .-> C
```

## Aufgaben und Buchungen

Unter **Buchungen** wird zunächst eine Buchungsposition mit Nummer und Buchungstext angelegt. Unter **Aufgaben** werden fachliche Aufgaben mit einer passenden Buchungsposition verknüpft. Eine Markdown-Definition beschreibt, welche Tätigkeiten dazugehören und welche nicht. Neue Copilot-Sessions erhalten den aktualisierten Katalog.

Die technische Aufgaben-ID (z. B. ein Jira-Ticket) bleibt von der Katalogaufgabe und der Buchungsposition getrennt. Dadurch können verschiedene Tickets zu derselben Buchungsposition gehören.

```mermaid
flowchart LR
    A[Copilot-Aktivität] --> B[Technische Aufgaben-ID]
    A --> C{Passende Katalogaufgabe?}
    D[tasks.csv] --> C
    E[Markdown-Definitionen] --> C
    C -- Eindeutig --> F[Katalogaufgabe]
    C -- Unklar --> G[Nicht zugeordnet]
    F --> H[Buchungsposition aus bookings.csv]
    G --> I[Manuelle Zuordnung im Dashboard]
    I --> F
    H --> J[Buchungsübersicht]
    J --> K[CSV-Export zur Prüfung]
```

**Beispiel:** Die Tickets `DEV-101` und `DEV-102` werden der Katalogaufgabe `GENAI-DEV` und damit der Buchungsposition `10021` zugeordnet. Die Buchungsübersicht gruppiert deren erfasste Laufzeiten und zeigt den hinterlegten Buchungstext an. Die IDs sind fiktiv.

## Lokale Daten

```text
%USERPROFILE%/AI-Worklog/
├── daily/YYYY-MM-DD.csv          # Eine CSV pro Tag mit den Aktivitäten
├── tasks/tasks.csv               # Aufgabenkatalog
├── bookings/bookings.csv         # Buchungsnummern und Buchungstexte
├── definitions/<task_id>.md      # Fachliche Zuordnungsregeln
├── exports/YYYY-MM-DD-bookings.csv
├── sessions/                     # Laufende Session-Zustände
├── logs/                         # Technische Diagnose
└── backups/                      # Gesicherte alte Hook-Konfiguration
```

Worklog überträgt keine Daten an einen eigenen externen Dienst. Copilots eigene Modellkommunikation bleibt davon unabhängig; der bereitgestellte Aufgabenkontext kann vom Copilot-Modell verarbeitet werden. Keine vertraulichen Worklog-Dateien ins Repository einchecken. CSV-Dateien während laufender Erfassung nicht direkt bearbeiten.

## Wichtige Hinweise

- **Copilot-Laufzeit ist keine menschliche Arbeitszeit.** Buchungsvorschläge sind zu prüfen; Zeitgruppen können sich überschneiden. Eine automatische Kundenabrechnung ist nicht vorgesehen.
- Die fachliche Dokumentation und automatische Zuordnung hängen vom Modell und den Toolfreigaben ab. Fehlende Zuordnungen lassen sich manuell korrigieren.
- Version 0.1.0 ist eine Preview. Simulierte Hook-Ereignisse und Engine-Tests wurden durchgeführt; der vollständige Windows-Live-Test mit VS Code und Copilot steht noch aus. Wochen-/Monatsansicht, Timeline und PhpStorm sind nicht Bestandteil dieser Version.
- Vor Deaktivierung oder Deinstallation laufende Aufträge beenden und `AI Worklog: Hooks entfernen (vor Deinstallation)` ausführen. Die lokalen Daten bleiben erhalten. Die alte portable Installation nicht gleichzeitig weiterbetreiben.

Lizenz: [MIT](https://github.com/Frxnklyn/AI-Worklog-VS-Code-Extansion/blob/main/LICENSE).
