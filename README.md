# microPLAN Kapazitäts- und Projektplanung

Interner Flask-Prototyp für die Kapazitäts- und Projektplanung mit synthetischen Demodaten. Die Anwendung zeigt Wochen- und Monatskapazitäten, Tagesplanung, Projektbudget, Aufgaben und Klärungsfälle. Die Oberflächen verwenden deutsche Beschriftungen und die Zeitzone Europe/Berlin.

## Lokal starten

Voraussetzungen sind Python 3.12, ein Terminal und Zugang zur Python-Paketquelle. Die Befehle im Repository-Stamm ausführen.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m flask --app microplan run --port 3000
```

Auf demselben Rechner lässt sich das Dashboard unter `http://127.0.0.1:3000` öffnen. Die SQLite-Datei unter `instance/microplan.sqlite` wird beim ersten Start migriert und einmalig befüllt. Der Demoplan beginnt am darauffolgenden Montag. Änderungen bleiben beim Neuladen und Neustart erhalten.

Zum ausdrücklichen Zurücksetzen der lokalen Demodaten den Server beenden und folgenden Befehl ausführen. Er fragt vor dem Ersetzen der Planung, Aufgaben und Importe nach Bestätigung.

```bash
python -m flask --app microplan demo-reset
```

## Demofunktionen

- **Kapazitätsplanung** zeigt standardmäßig acht Wochen. Team-, Personen- und Datumsfilter grenzen die Heatmap ein. Eine Zelle öffnet den Rechenweg für die Woche, einschließlich Sollzeit, Sperren, Auftragsbeiträgen und Konflikten.
- **Tagesplanung** erfasst und bearbeitet Beratung, Kundentermine, Reisen und Sperren. Ein Outlook-Demotermin kann einem EO-Auftrag und für jeden internen Teilnehmer einem vorhandenen Einsatz zugeordnet werden. Bei einer Verknüpfung gilt der manuelle Einsatz als kanonische Planung. Stornierte und abgelehnte Einträge belegen keine Zeit, vorläufige Einträge werden separat ausgewiesen.
- **Projekte** zeigt das Beratungsbudget in Stunden, Beratungs-Ist, Reise-Ist, Budgetrest und Restschätzung. Künftige Beratung außerhalb der gewählten Daten und noch nicht terminierter Arbeitsaufwand sind sichtbar. Eine neue Restschätzung wird mit Zeitstempel gespeichert.
- **Aufgaben und Fristen** zeigt Zuständigkeiten sowie Importherkunft. Ein konkreter Einsatz wird separat aus der Aufgabe heraus geplant. Die Frist allein beansprucht keine Kapazität.
- **Monatsübersicht** summiert die tatsächlichen Tage des gewählten Monats. Die Stunden eines Beratungstags und die Feiertagsregion vorhandener Arbeitszeitmodelle sind einstellbar. Die Demomodelle beginnen mit Niedersachsen.
- **Klärungsliste** zeigt fehlende Modelle, Auftragszuordnungen, offene Reisezeiten, Importkonflikte und einen simulierten HRworks-Lesefehler mit letztem gültigen Stand.
- **Excel-Import** stellt eine synthetische XLSX-Datei zum Download bereit. Auftrag und Planname auswählen, Datei prüfen, Personen und Status zuordnen und die Auswahl bestätigen. Beim Wiederholungsimport denselben Auftrag und Plannamen verwenden. Interne Namen werden bei exakter Übereinstimmung vorgeschlagen. Mehrere Namen im Quellfeld mit Semikolon trennen. Andere Namen bleiben als externe Beteiligte sichtbar. Eine optionale Spalte `Aufgaben-ID` hält die Zuordnung auch beim Sortieren stabil. Bei mehrdeutigen Zuordnungen oder lokalen Änderungen verlangt die Vorschau eine explizite Entscheidung. Fehlende Zeilen löschen keine Aufgaben.

## Tests

```bash
python -m pytest -q
```

Die Tests prüfen den Start, dauerhafte Änderungen und den ausdrücklichen Reset, die Rechenbeispiele aus der Abnahme, Teilzeit, Nullkapazität, Feiertage, Überschneidungen, Quellenausfall, Filter sowie den atomaren Excel-Import mit Wiederholung und Konflikten. Sie verwenden getrennte temporäre Datenbanken. In einer frischen Python-Umgebung bestanden alle 18 Tests. Die Hauptansichten, Filter, Wochendetails und die XLSX-Vorschau wurden zusätzlich im laufenden Chromium geprüft.

## Annahmen und Grenzen

- Personenkapazität entsteht aus einem zusammenhängenden Sollzeitfenster pro Wochentag. Feiertage folgen der Region des gültigen Modells. Abwesenheiten und Sperren werden innerhalb des Fensters als Intervallvereinigung abgezogen. Bestätigte überlappende Einsätze bleiben als einzelne Arbeitsverpflichtungen sichtbar und werden als Konflikt markiert.
- Reisezeit innerhalb des Sollzeitfensters zählt als Belegung. Reise außerhalb des Fensters oder bei unbekanntem Modell wird separat ausgewiesen. Für Zeiträume ohne vollständiges Arbeitszeitmodell bleibt die Kapazität unbekannt. Teamwerte für freie und überplante Zeit summieren die Personenwerte getrennt.
- Die Zeitintervalle werden mit Zeitzone als UTC gespeichert. Mehrdeutige oder übersprungene Ortszeiten beim Sommerzeitwechsel weist das Eingabeformular zurück. Historische Kalenderzeiträume zeigen die gespeicherte Planung, während die Projektübersicht nur künftig verbleibende Einsatzminuten anrechnet.
- Arbeitszeitmodelle, Stammdaten, Ist-Zeiten und Quellobjekte stammen aus reproduzierbaren Demo-Fixtures. Die DATEV-EO-, Outlook- und HRworks-Datenübernahme ist für unabhängige lesende Adapter vorgesehen. Es gibt keine echten Verbindungen, Synchronisierung oder Rückschreibungen.
- SQLite wird über nummerierte Migrationen aufgebaut. Routinen in `repository.py` liefern die Daten an `planning.py`, das fachliche Regeln ohne Abhängigkeit von Flask berechnet. Für PostgreSQL müssen Verbindung, Migrationen und SQL-Bindung im Datenzugriff portiert und separat getestet werden.
- Die Demo enthält keine Benutzeranmeldung oder Teamrechte. Formularschutz und Versionsprüfungen sichern lokale Bearbeitungsschritte. Für den Team-Betrieb sind zusätzlich Unternehmensanmeldung, Rollen, Datensicherung und eine Betriebsumgebung erforderlich.

## Fachliche Grundlagen

- [Projektbriefing](docs/PROJEKTBRIEFING.md)
- [Rechenregeln](docs/RECHENREGELN.md)
- [Datenmodell und Schnittstellen](docs/DATENMODELL.md)
- [Excel-Import](docs/EXCEL_IMPORT.md)
- [Abnahmekriterien](docs/ABNAHME.md)
- [Roadmap](docs/ROADMAP.md)
