# Arbeitsanweisungen für Codex

## Auftrag und Reihenfolge
Lies README.md, docs/PROJEKTBRIEFING.md, docs/RECHENREGELN.md, docs/DATENMODELL.md, docs/EXCEL_IMPORT.md und docs/ABNAHME.md. Setze danach docs/ERSTER_CODEX_AUFTRAG.md um. Das Ziel ist ein funktionierender Prototyp; bleibe nicht bei einem Konzept stehen.

## Umsetzung
- Prüfe vorhandenen Code zuerst und erhalte brauchbare Teile. In diesem Startpaket ist noch kein App-Code enthalten.
- Python/Flask, Templates und überschaubares JavaScript verwenden. SQLite mit Migrationen für Entwicklung; spätere PostgreSQL-Nutzung vorbereiten.
- Dauerhaft speichern: Aufträge, Mitarbeiter, Arbeitszeitmodelle, Aufgaben, Zuordnungen und manuelle Planung.
- Geldbeträge sind für Kapazitätsplanung nicht erforderlich. Zeitberechnungen intern mit ganzzahligen Minuten durchführen.
- Europäische Datumsanzeige, deutsche Beschriftungen, Zeitzone Europe/Berlin; externe Zeitstempel mit Zeitzoneninformationen behandeln.
- Benutze ausschließlich synthetische Demodaten. Keine Zugangsdaten, echten Kalender oder Kundendateien voraussetzen.
- Unbekannte Kapazität, fehlende Reisezeiten und veraltete Quellen ausdrücklich anzeigen; fehlende Werte nicht in scheinbar freie Zeit umwandeln.
- Fehlende Detailentscheidungen als dokumentierte Annahme lösen. Frage nur nach Informationen, die eine sichere Umsetzung tatsächlich blockieren.
- Änderungen an Planungen serverseitig validieren. Im produktionsnahen Mehrbenutzerbetrieb Rechte und Versionskonflikte berücksichtigen.
- Importvorschau verändert keine Fachdaten. Wiederholte Imports dürfen keine Duplikate erzeugen.
- Keine realen DATEV-, Outlook- oder HRworks-Zugänge und keine automatischen Rückschreibungen implementieren. Adaptergrenzen dokumentieren, keine angeblich fertigen Schnittstellen vortäuschen.
- Keine Cloudkonten, Hostingbuchungen oder Deployments für den Prototyp voraussetzen. Keine GitHub-Actions-Workflows oder automatischen Deployments in diesem ersten Auftrag anlegen. Tests in der Entwicklungsumgebung ausführen.

## Fachliche Qualität
Tests müssen die Fälle in docs/ABNAHME.md nachweisen, insbesondere Doppelzählung, Reisezeit, Frist versus Termin, Teilzeit, Nullkapazität und Wiederholungsimport. Keine willkürliche Anzahl Tests anstreben. Prototyp tatsächlich starten und Ansichten nach Möglichkeit im Browser prüfen. Bei nicht möglicher visueller Prüfung die Einschränkung nennen.

## Abschluss eines Auftrags
README mit tatsächlich geprüften Befehlen aktualisieren. Dokumentiere implementierte Funktionen, Testergebnis und offene Einschränkungen. Kennzeichne den Demo-Betrieb. Keine Produktionsreife oder Echtzeitintegration behaupten. Liefere auf einem Arbeitsbranch einen überprüfbaren Änderungsvorschlag bzw. Pull Request, soweit die Umgebung das unterstützt.
