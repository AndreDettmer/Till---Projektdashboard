# Fachliche Rechenregeln

## Einheiten und Zeiträume
Minuten intern, Stunden und optional Tage in der Oberfläche. Tagesäquivalent = Stunden / konfigurierbare Stunden pro Beratungstag. Nicht pauschal 21 Arbeitstage pro Monat als individuelle Verfügbarkeit verwenden. Vertragsarbeitszeit und Arbeitstage müssen je Person und Gültigkeitszeitraum vorliegen. Feiertagsregion ist konfigurierbar; Annahmen im Demo sichtbar.

## Tages- und Wochenkapazität
Sollzeit aus Arbeitszeitmodell minus innerhalb der Sollzeit liegenden Abwesenheiten und internen Sperrzeiten = projektbezogen verfügbare Zeit. Überschneidende Abwesenheiten als Intervallvereinigung abziehen; Urlaub aus HRworks und Outlook nicht doppelt abziehen.

Belegung besteht aus bestätigten zukünftigen Arbeitseinsätzen, Kundenterminen und zugehörigen Reisezeiten. Ein interner Termin wird entweder als Sperrzeit oder Belegung berücksichtigt, niemals in beiden Kategorien. Reise außerhalb regulärer Arbeitszeit separat zeigen; sie erzeugt nicht automatisch eine doppelte Kürzung innerhalb der Sollzeit. Gleichzeitige Einsätze als Konflikt anzeigen.

Rest = verfügbar - belegt. Frei = max(Rest,0); Überplanung = max(-Rest,0). Team-Frei und Team-Überplanung getrennt summieren; Überlast einer Person nicht durch freie Stunden einer anderen unsichtbar machen.

Bei 0 Kapazität keinen Prozentwert berechnen. Bei fehlendem Arbeitszeitmodell Kapazität als unbekannt kennzeichnen. Bei Quellausfall letzten gültigen Stand als veraltet anzeigen. Nicht betroffene Daten dürfen sichtbar bleiben, aber fehlende Beiträge nicht als null vortäuschen.

## Projektbudget und Restplanung
Passende Ist-Zeiten = fachliche Zeiten, die zum Beratungsbudget gehören. Reise-Ist separat führen. Planbudget minus passende Ist-Zeiten ergibt rechnerischen Budgetrest, der auch negativ sein darf und eine Überschreitung zeigt.

Verbleibender Arbeitsaufwand = aktuelle manuelle Restschätzung, falls gepflegt; andernfalls vorläufig max(Budgetrest,0). Bei Budgetüberschreitung ohne Restschätzung Warnung anzeigen: null Budgetrest bedeutet nicht automatisch null noch zu leistende Arbeit.

Noch einzuplanender Aufwand = max(Restschätzung - zukünftige zum Budget gehörende Einsätze,0). Zusätzlich zeigen, wenn zukünftige Einsätze die Restschätzung überschreiten. Reiseblöcke nicht vom Beratungsrest abziehen. Aufwand und Termine nicht automatisch gleichmäßig zwischen EO-Start und EO-Ende verteilen. Offene Arbeit ohne Tagestermin getrennt von bereits belegter Kapazität ausweisen.

## Mehrere Quellen
Ein Arbeitseinsatz kann in der manuellen Planung und als Outlook-Termin vorliegen; über eine explizite Verknüpfung einmal zählen. Kundennamen sind Zuordnungsvorschläge, keine eindeutigen IDs. Unzugeordnete kapazitätswirksame Termine blockieren Zeit trotzdem. Stornierte oder abgelehnte Termine nicht als feste Belegung übernehmen; vorläufige Termine separat ausweisen.

Ist-Zeiten sind Vergangenheit und werden nicht zusätzlich zur zukünftigen Planung auf dieselben Stunden addiert. Auch Ist-Zeiten außerhalb des EO-Planungszeitraums berücksichtigen, sofern sie zum Auftrag gehören.

## Fristen und Reisen
Eine Fälligkeit belegt keine Dauer am Fälligkeitstag. Um diese Aufgabe zu erledigen, können gesonderte Einsätze eingeplant werden. Verantwortliche und tatsächliche Teilnehmer getrennt führen. Nur interne, tatsächlich eingeplante Personen verbrauchen Teamkapazität.

Terminart: remote / vor Ort / ungeklärt. Vorhandene Reisekalendereinträge verknüpfen; fehlende Reisezeit als ungeklärt anzeigen. Standardreisezeit kann je Person/Ausgangsort und Kunde vorgeschlagen und bestätigt werden. Keine automatische Entfernungsschätzung ohne ausdrücklich umgesetzte Datenquelle. Vorgeschlagene Zeiten nicht als bereits bestätigte Termine darstellen.
