# Abnahme und fachliche Tests

Diese Fälle sind Sollvorgaben für den Neuaufbau, keine Behauptung über bereits bestandene Tests.

## A. Start und Speicherung
Die App ist anhand README in frischer Entwicklungsumgebung startbar. Sichtbarer Demo-Modus. Änderungen an Einsätzen und Restschätzungen bleiben nach Neustart erhalten. Demo-Reset nur ausdrücklich, kein Reset bei jedem Start.

## B. Beispielrechnung ohne Doppelzählung
Synthetische Person A hat 40 h Soll in einer Woche. Urlaub 8 h und interner Sperrtermin 4 h, ohne Überschneidung: verfügbar 28 h. Auf Auftrag A stehen 16 h feste Beratung, auf Auftrag B 8 h: 24 h Beratung. Zusätzlich 2 h bestätigte Reise: Gesamtbelegung 26 h, Rest 2 h.

Die 16 h von Auftrag A sind sowohl als lokaler Einsatz als auch als verknüpfter Outlook-Demosatz vorhanden. Das bleibt 16 h, nicht 32 h. Eine Excel-Aufgabe mit Frist am Freitag verändert die Belegung nicht. Vergangene Ist-Buchungen erhöhen nicht die zukünftige Wochenbelegung.

## C. Projektbudget
Auftrag A: 66 h Beratungsbudget, 12 h Beratungs-Ist und 1,5 h Reise-Ist. Rechnerischer Budgetrest 54 h. Von diesen Reststunden sind 16 h künftig fest eingeplant: noch einzuplanen 38 h. Reise separat anzeigen. Manuelle Restschätzung 40 h ersetzt für Arbeitsplanung den Budgetrest: 24 h noch einzuplanen, Budgetrest bleibt separat 54 h.

## D. Grenzfälle
- Arbeitszeitmodell 6 h Montag bis Donnerstag, Freitag 0 h: 24 h Soll bei feiertagsfreier Woche.
- 0 h verfügbar und 2 h Einsatz: 2 h Überplanung, kein Prozentwert.
- Arbeitszeitmodell fehlt: unbekannt statt 0 h oder frei.
- 4 h Urlaub zusätzlich in beiden Demo-Quellen: nur 4 h Abzug.
- Zwei sich überlappende Sperren von 09–12 und 11–14: 5 h Abzug bei passender Sollzeit, nicht 6 h.
- 30 h verfügbar und 32 h geplant bei Person A: 2 h Überplanung. Person B hat 10 h frei. Team zeigt 10 h frei UND 2 h überplant.
- Unzugeordneter bestätigter Kundentermin: Zeit blockiert, Klärung sichtbar.
- Vor-Ort-Termin ohne Reisezeit: Warnhinweis; keine Annahme null Reisezeit.
- Kalendertermin mit mehreren internen Teilnehmern: Belegung pro tatsächlichem Teilnehmer; externe Teilnehmer verändern Teamkapazität nicht.
- Stornierter Einsatz blockiert nicht; vorläufiger Einsatz wird separat dargestellt.
- Planung 66 h, passende Ist-Zeit 70 h, keine Restschätzung: Budgetüberschreitung 4 h und offene Restschätzung; nicht scheinbar abgeschlossen.
- Letzter Import scheitert: letzter gültiger Stand sichtbar, aber veraltet.

## E. Excel
Importvorschau ohne Seiteneffekt; identischer Zweitimport ohne Duplikate; Friständerung wird erkannt; Umbenennen/Sortieren ohne ID erzeugt bei Mehrdeutigkeit Klärung; fehlende Zeile löscht nicht automatisch; manuell bearbeitete Daten werden nicht still überschrieben. Reine Fristen beeinflussen Heatmap nicht.

## F. Oberfläche
Team-, Mitarbeiter- und Zeitraumfilter funktionieren. Tages- und Wochenansichten erklären ihre Zahlen. Monatsansicht summiert reale Tage und Arbeitszeitmodelle. Stunden pro Beratungstag sind sichtbar konfigurierbar. Farben werden durch Zahlen/Text ergänzt. Außerhalb des angezeigten Zeitraums verbleibende Projektarbeit ist als solche erkennbar.
