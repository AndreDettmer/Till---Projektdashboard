# microPLAN Kapazitäts- und Projektplanung

Startpaket für den Neuaufbau mit Codex. Stand: 04.12.2026.

## Status dieses Repositorys
Dieses Paket enthält Anforderungen, Rechenregeln, Abnahmekriterien und einen Implementierungsauftrag. Es enthält noch keine lauffähige Anwendung und keinen wiederhergestellten Quellcode aus dem früheren Repository.

Der vorherige Entwicklungsstand wurde im Projektverlauf als Python-/Flask-Prototyp mit Heatmap, Filtern, individuellen Arbeitszeiten und Excel-Import einschließlich Vorschau und Wiederholungsimport beschrieben. Der alte Code und die damals gemeldeten Testergebnisse liegen hier nicht vor und gelten nicht als Nachweis für diesen Neuaufbau.

## Ziel
Eine dauerhaft nutzbare Webanwendung für Teamleiter: freie Kapazitäten erkennen, Aufträge und Kundentermine zusammenführen, Tagesplanung bearbeiten und Fristen verfolgen. Zugriff später unabhängig von ChatGPT über einen gemeinsam erreichbaren Server.

## Jetzt anfangen
1. `ANLEITUNG_NEUSTART.md` lesen.
2. Repository mit diesem Inhalt anlegen.
3. Repository in Codex auswählen.
4. Den Inhalt von `docs/ERSTER_CODEX_AUFTRAG.md` als Auftrag übergeben.

## Fachliche Grundlagen
- [Projektbriefing](docs/PROJEKTBRIEFING.md)
- [Rechenregeln](docs/RECHENREGELN.md)
- [Datenmodell und Schnittstellen](docs/DATENMODELL.md)
- [Excel-Import](docs/EXCEL_IMPORT.md)
- [Abnahmekriterien](docs/ABNAHME.md)
- [Roadmap](docs/ROADMAP.md)

## Entwicklungsvorgabe
Python + Flask für den ersten Neuaufbau; serverseitige HTML-Ansichten mit gezieltem JavaScript; SQLite als persistenter Entwicklungsspeicher. Datenzugriff so strukturieren, dass später PostgreSQL möglich ist. Fachlogik von Oberfläche und Importen trennen.

Das ist eine technische Startentscheidung für diesen Neuaufbau. Hostinganbieter, Produktionsdatenbank und Unternehmensanmeldung sind noch nicht festgelegt. Für den ersten Prototyp sind keine bezahlten Dienste, keine echten Schnittstellen und kein Sprachmodellschlüssel nötig.

Codex ergänzt nach der Implementierung getestete Installations-, Start- und Testbefehle. Bis dahin gibt es keinen ausführbaren App-Startbefehl.
