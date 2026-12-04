# Kundenprojektplan importieren

## Bekannter Aufbau
Blatt `Projektplan`, in der bereitgestellten Beispieldatei Überschriften in Zeile 10:
- ToDo
- Was wird benötigt? / Was ist zu tun?
- Fälligkeit
- Zuständig
- Status
- Notiz / nächster Schritt

Zusatzblatt `Status & Hinweise`. Kopfbereich enthält Projektname, Fortschritt, Stand und Zählformeln. Der Import sucht die Überschriften und importiert Aufgabenzeilen; Formeln, Kennzahlen und Hinweiszeilen sind keine Aufgaben. Keine fest verdrahtete Anzahl Aufgaben verwenden. Der konkret hier geprüfte Beispielplan enthielt 23 Aufgaben; spätere Bearbeitungen können abweichen.

Statuswerte: Offen; In Bearbeitung; Wartet auf Rückmeldung; Zur Prüfung; Blockiert; Erledigt; Entfällt.

## Ablauf
1. Datei wählen und EO-Auftrag explizit auswählen.
2. Importvorschau mit Aufgaben, Datumswerten, Zuständigkeiten und Konflikten.
3. Interne Mitarbeiter und externe Beteiligte zuordnen. Mehrere Namen im Freitext nicht stillschweigend in mehrere volle Einsätze umwandeln.
4. Zeilenart offenlegen: Datum aus `Fälligkeit` standardmäßig als Frist interpretieren. Aus einer Frist keine Stundenbuchung erzeugen. Einen festen Termin erst nach Zuordnung bzw. Bestätigung mit Beginn, Ende und internen Teilnehmern planen.
5. Nach Bestätigung Aufgaben atomar speichern. Die Vorschau verändert keine Aufgaben.

## Wiederholungsimport
Optimal ist eine stabile Aufgaben-ID in einer zukünftigen Vorlage. Bestehende Dateien haben diese ID nicht. Deshalb einmalige Zeilenzuordnung speichern, Vergleich mit dem letzten Import ermöglichen und mehrdeutige Änderungen zur Klärung zeigen. Zeilennummer und Titel allein sind bei Sortieren oder Umbenennen keine dauerhaft verlässliche Identität.

Identischer Wiederholungsimport: keine Duplikate. Geänderte Fälligkeit: Aktualisierungsvorschlag. Geänderter Titel oder verschobene Zeile ohne ID: Zuordnung prüfen. Fehlende Zeilen nicht automatisch löschen. Bereits manuell bearbeitete Felder mit Konfliktentscheidung behandeln. Ungeklärte Positionen nicht still zusammenführen.

## Erste Implementierung
Unterstütze xlsx. Erzeuge optional per Anwendung eine synthetische Beispieldatei zum Download; keine echte Kundendatei fest im Repository speichern. Ungültige Datumsangaben, fehlende Spalten, leere Zeilen und unbekannte Statuswerte verständlich melden. Dateien mit Größenlimit und ohne Makro-/Formelausführung verarbeiten.
