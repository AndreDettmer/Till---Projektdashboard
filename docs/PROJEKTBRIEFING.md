# Projektbriefing

## Zielgruppe und Nutzen
Teamleiter bei microPLAN sollen laufend erkennen, welche Berater wann Kapazitäten für neue Projekte haben. Die Anwendung soll unabhängig vom persönlichen ChatGPT-Zugang dauerhaft als gemeinsame Webanwendung betrieben werden. Der erste Prototyp verwendet synthetische Daten und dient als Grundlage für diese Anwendung.

## Bestätigter Ist-Zustand
- Aufträge, Mitarbeiterzuordnung, Planaufwand und Ist-Zeiten liegen in DATEV EO comfort.
- In der aktuellen EO-Planung werden Start, Ende und Gesamtaufwand gepflegt; eine brauchbare taggenaue Einsatzplanung fehlt.
- Teilzeit bzw. Arbeitszeitmodelle sind in DATEV gepflegt.
- Urlaub und andere Abwesenheiten werden in HRworks und Outlook geführt; die führende Quelle je Abwesenheitsart ist noch festzulegen.
- Feste Kundentermine stehen in Outlook. Meist nennt der Betreff den Kunden, nicht die EO-Auftragsnummer.
- Kundenprojektpläne werden als Excel-Dateien geführt. Jeder dieser Pläne gehört laut aktueller fachlicher Festlegung zu einem EO-Auftrag. Nicht automatisch aus dem Kundennamen auf diesen Auftrag schließen.
- Excel mischt feste Termine und reine Fälligkeiten. Zuständigkeiten können mehrere interne oder externe Personen umfassen.
- Reisezeiten gehören nicht zum Beratungs-Planbudget und werden nicht einzeln abgerechnet. Sie verbrauchen dennoch Kapazität.
- Outlook-Reiseblöcke sind uneinheitlich; Till trägt insbesondere längere Anreisen ein. Fehlender Reiseblock bedeutet nicht Remote-Termin oder null Reisezeit.

## Erste Ansichten
1. Teamübersicht als Wochen-Heatmap mit verfügbar, belegt, frei und überplant; Zeitraum frei wählbar, zunächst acht Wochen.
2. Tagesansicht mit Terminen, internen Planungen, Reisezeiten und Sperrzeiten.
3. Projektübersicht mit Planbudget, passenden Ist-Zeiten, Restschätzung, zukünftig eingeplantem Aufwand und noch einzuplanender Arbeit.
4. Aufgaben und Fristen mit Zuständigkeit, Status und Importherkunft.
5. Klärungsliste: unzugeordnete Termine, fehlende Reisezeiten, unbekannte Kapazität, Importkonflikte und veraltete Quellen.
6. Monatsübersicht mit Stunden und nachvollziehbarer Umrechnung in Tage.

## Bedienung
Deutsch, übersichtlich und für Teamleiter verständlich. Zahlen neben Farben anzeigen. Team-/Mitarbeiter-/Zeitraumfilter. Details müssen den Rechenweg und die Beiträge einzelner Aufträge zeigen. Änderungen an Tagesplanungen müssen nach Neuladen und Neustart erhalten bleiben.

## Prioritäten
Zuerst verlässliche Rechenlogik und bearbeitbarer Prototyp. Anschließend wiederkehrende Datenübernahme und Mehrbenutzerbetrieb. Szenarien und KI-Erklärungen sind spätere Erweiterungen. Verbindliche Kapazitäten werden deterministisch berechnet.
