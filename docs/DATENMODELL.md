# Datenmodell und Integrationsgrenzen

Dies ist ein fachlicher Entwurf. Codex implementiert ein angemessen schlankes relationales Modell und dokumentiert Abweichungen.

| Entität | Wesentliche Felder |
|---|---|
| Team / Mitarbeiter | stabile ID, Name, Team, externe Quell-IDs |
| Arbeitszeitmodell | Mitarbeiter, gültig von/bis, Sollminuten je Wochentag, Feiertagsregion |
| Kunde | interne ID, externer Kundenschlüssel, Bezeichnung |
| Auftrag | interne ID, vollständiger EO-Schlüssel inklusive relevanter Teilaufträge, Kunde, Zuständigkeit, Start/Ende, Planminuten, Status |
| Auftragszuordnung | Auftrag, Mitarbeiter, Rolle, optional zugeordneter Anteil; Verantwortung von Ausführung unterscheiden |
| Ist-Buchung | stabile Quell-ID, Auftrag, Mitarbeiter, Leistungsdatum, Minuten, Zeitart, budgetrelevant |
| Aufgabe | stabile interne ID, Auftrag, Titel, Beschreibung, Typ, Frist, Status, Notiz, Verantwortliche, Herkunft |
| Einsatz | Auftrag optional, Aufgabe optional, Mitarbeiter, Beginn/Ende, Einsatzart, Bestätigungsstatus, Versionsnummer |
| Kalenderobjekt | Quellsystem, Kalender-ID, stabile Ereignis-/Instanz-ID, Beginn/Ende mit Zeitzone, Teilnehmer, Terminart, letzter Quellstand |
| Abwesenheit | Mitarbeiter, Zeitraum, Art, Quelle, Zuordnung für Dubletten |
| Quellverknüpfung | externe Datensätze zu einem kanonischen Einsatz; mehrere Quellen dürfen keine neue Belegung erzeugen |
| Importlauf | Quelle, Datei-/Quellkennung, Zeitpunkt, Status, Fehler, aktive Datenversion |
| Importposition | Quellzeile, interner Datensatz, Vorschlag, Konflikt, bestätigte Entscheidung |
| Restschätzung | Auftrag, Restminuten, Stand, Kommentar, Bearbeiter |

## Datenzugriff
Adapter für EO-Aufträge, EO-Ist-Zeiten, Arbeitszeitmodelle, Kalender, Abwesenheiten und Kundenpläne getrennt von Fachlogik halten. Erste Version nutzt Demo-Adapter und manuelle/Dateiimporte. API- oder Exportmöglichkeiten der echten Systeme sind noch nicht geprüft. Keine Direktzugriffe auf produktive DATEV-Datenbanken erfinden.

Für spätere Synchronisation: stabile IDs, Änderungszeitpunkte, Stornierungen/Löschungen, Serieninstanzen und Wiederholbarkeit berücksichtigen. Neue gültige Datenstände konsistent aktivieren; Fehler dürfen nicht still zu leerer Planung führen. Quellimporte überschreiben lokale Zuordnungen und manuelle Ergänzungen nicht ungeprüft.

## Betrieb und Benutzer
Entwicklungsdaten in SQLite, fachliche Dienste unabhängig vom Speichertyp. Später PostgreSQL und Unternehmensanmeldung nach IT-Abstimmung. Teamleiterrechte serverseitig prüfen; Demo-Rollenauswahl ist kein echter Login. Gleichzeitige Bearbeitung mit Versionsprüfung absichern. Produktiver Betrieb benötigt persistente Datenspeicherung, Sicherung, Wiederherstellung und Betriebsverantwortung.
