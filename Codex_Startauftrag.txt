Lies zuerst AGENTS.md und README.md sowie die fachlichen Dokumente in docs, insbesondere PROJEKTBRIEFING.md, RECHENREGELN.md, DATENMODELL.md, EXCEL_IMPORT.md und ABNAHME.md.

Erstelle jetzt den ersten funktionierenden Prototyp unserer internen microPLAN-Kapazitäts- und Projektplanungsanwendung. Das Repository enthält ein neues Startpaket; der alte Quellcode ist nicht verfügbar. Falls inzwischen App-Code vorhanden ist, prüfe und ergänze ihn, statt ihn blind zu überschreiben.

Ziel ist eine später dauerhaft gemeinsam nutzbare Webanwendung für Teamleiter. Für diesen Auftrag entwickelst du mit synthetischen Beispieldaten in der Entwicklungsumgebung. Hosting und echte Schnittstellen sind keine Voraussetzung.

Technischer Rahmen: Python + Flask, serverseitige Templates und gezieltes JavaScript; SQLite mit nachvollziehbarer Schemaentwicklung. Fachlogik, Datenzugriff und Importe trennen. PostgreSQL und spätere lesende Adapter für EO comfort, Outlook und HRworks vorbereiten, ohne echte Zugriffe oder Rückschreibungen zu behaupten. Lege installierbare Abhängigkeiten mit nachvollziehbaren Versionsangaben fest.

Implementiere:
1. Persistente Mitarbeiter, Teams, individuelle Arbeitszeitmodelle je Wochentag, Aufträge, Ist-Zeitarten, Abwesenheiten, Aufgaben und Einsätze.
2. Wochen-Heatmap für acht Wochen mit frei wählbarem Zeitraum sowie Team- und Mitarbeiterfilter. Verfügbar, belegt, frei und überplant als Zahlen und Farben anzeigen; Details erklären die Rechnung.
3. Bearbeitbare Tagesplanung mit Kundenterminen, manuellen Einsätzen, Reisen und Sperrzeiten. Änderungen bleiben nach Neuladen und Neustart erhalten. Start/Ende plausibilisieren und Konflikte zeigen.
4. Projektübersicht: Beratungsbudget, fachliche Ist-Zeiten, Reise-Ist separat, rechnerischer Budgetrest, manuelle Restschätzung, künftig eingeplante Beratung und noch einzuplanende Arbeit.
5. Aufgaben-/Fristenübersicht sowie Monatsübersicht mit Stunden und konfigurierbarer Umrechnung in Beratungstage.
6. Klärungsliste für fehlende Zuordnung, unklare Reisezeit und unbekannte bzw. veraltete Daten. Unzugeordnete feste Termine belegen Kapazität trotzdem.
7. Outlook-Demoobjekte mit expliziter Zuordnung zum EO-Auftrag und Verknüpfung zu bestehenden Einsätzen; derselbe Einsatz darf nur einmal zählen.
8. Excel-xlsx-Import mit Auftragselektion, Vorschau, Personen-/Statuszuordnung, bestätigter Übernahme, Wiederholungsimport und Konfliktbehandlung. Struktur nach docs/EXCEL_IMPORT.md unterstützen. Reine Fälligkeiten niemals automatisch als Arbeitsstunden buchen. Stelle eine synthetische Beispieldatei zum Testen bereit.
9. Reproduzierbare Demodaten für mehrere Personen, Teilzeit, mehrere Projekte, Überplanung, offenen Planungsbedarf und Klärungsfälle. Demo-Kennzeichnung und ausdrücklicher Reset, kein Zurücksetzen beim Start.

Setze alle fachlichen Abnahmefälle aus docs/ABNAHME.md als passende automatisierte Tests um und ergänze sinnvolle Start-/Importprüfungen. Führe sie aus. Starte die App und prüfe die Hauptansichten nach Möglichkeit im Browser. Nenne fehlende Prüfmöglichkeiten ausdrücklich.

Erstelle übersichtliche deutsche Oberflächen. Keine echte Anmeldung vortäuschen: einen etwaigen Demo-Nutzerwechsel klar als Demo markieren. Die produktive Anmeldung und Teamrechte gehören zum folgenden Betriebsschritt.

Keine GitHub-Actions-Workflows, keine Hostingbuchung und kein Deployment in diesem Auftrag. Kein OpenAI-API-Schlüssel erforderlich. Triff normale Implementierungsentscheidungen selbstständig und dokumentiere sie. Liefere Code statt nur eines Umsetzungsvorschlags.

Arbeite auf einem eigenen Branch. Aktualisiere README mit getesteten Installations-, Start-, Demo- und Testbefehlen und dokumentiere verbleibende Einschränkungen. Stelle einen Pull Request bereit, soweit diese Umgebung das unterstützt, oder liefere einen überprüfbaren Diff. Berichte zum Abschluss kurz, was funktioniert, welche Tests bestanden haben und was noch keine echte Anbindung besitzt.
