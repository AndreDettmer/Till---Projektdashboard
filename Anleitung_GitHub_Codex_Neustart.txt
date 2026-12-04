# Einrichtung des neuen Projekts
Stand: 04.12.2026. Namen einzelner Menüpunkte können je nach Oberfläche abweichen.

## 1. ZIP entpacken
`datev_dashboard_neustart.zip` lokal entpacken. Im Ordner `datev-kapazitaetsdashboard` liegen README.md, AGENTS.md, diese Anleitung, .gitignore und docs.

## 2. GitHub-Repository anlegen
- Im neuen GitHub-Konto anmelden.
- Über „New repository“ ein Repository anlegen.
- Name: `datev-kapazitaetsdashboard`.
- Beschreibung: `Interne Kapazitäts- und Projektplanung für microPLAN`.
- Sichtbarkeit: Private.
- README aktivieren, damit das Repository sofort einen ersten Commit und einen Standardbranch besitzt. Die erzeugte README wird durch unsere Datei ersetzt.
- Für Gitignore „None“ wählen; unsere .gitignore wird anschließend hochgeladen.
- Lizenz zunächst „None“; eine öffentliche Open-Source-Lizenz ist keine Voraussetzung für das interne Projekt.
- „Create repository“ wählen.

## 3. Dateien hochladen
- Im neuen Repository „Add file“ > „Upload files“ öffnen.
- Den INHALT des entpackten Ordners hochladen: README.md, AGENTS.md, ANLEITUNG_NEUSTART.md, .gitignore und den Ordner docs.
- Den äußeren Ordner nicht als zusätzliche Ebene hochladen. README.md und AGENTS.md müssen direkt oben im Repository liegen.
- .gitignore kann im Dateidialog ausgeblendet sein. Gegebenenfalls über „Add file“ > „Create new file“ eine Datei mit exakt diesem Namen anlegen und den Inhalt aus dem Paket übernehmen.
- Commit-Nachricht: `Projektgrundlagen für Kapazitätsdashboard anlegen`.
- Für diese initialen Dateien direkt auf main speichern; falls der Standardbranch anders heißt, diesen verwenden.
- Kontrollieren: docs enthält PROJEKTBRIEFING.md, RECHENREGELN.md, DATENMODELL.md, EXCEL_IMPORT.md, ABNAHME.md, ROADMAP.md, ERSTER_CODEX_AUFTRAG.md und OFFENE_PUNKTE_IT.md.
- Das ZIP selbst nicht als Ersatz für die entpackten Projektdateien hochladen.

## 4. Neuen GitHub-Zugang in Codex verbinden
- Codex im Browser öffnen: https://chatgpt.com/codex
- In der Repository-Auswahl bzw. den Einstellungen die GitHub-Verbindung prüfen. Wenn noch das alte Konto ausgewählt ist, zum neuen Konto wechseln bzw. die alte Verbindung trennen und neu autorisieren.
- Bei der GitHub-Autorisierung das neue Konto auswählen und Zugriff auf dieses private Repository freigeben. Ein Repository-Zugriff kann auf „Only select repositories“ beschränkt werden.
- Falls Codex das Repository noch nicht sieht, die Repository-Berechtigung der Verbindung prüfen und die Liste aktualisieren.
- Als Arbeitsrepository `NEUER-BENUTZERNAME/datev-kapazitaetsdashboard` wählen, als Ausgangsbranch main bzw. den tatsächlichen Standardbranch.
- Die bestehende Verbindung in diesem Chat und die Verbindung in Codex können getrennt verwaltet sein. Beide müssen bei Nutzung auf das richtige Konto zeigen.

## 5. Entwicklungsumgebung
- Eine Standard-/Cloud-Entwicklungsumgebung auswählen, falls Codex danach fragt.
- Zu Beginn keine eigenen Setup-Skripte, Secrets oder Umgebungsvariablen erforderlich. Das Repository hat zunächst nur Dokumentation; Codex legt mit dem Code auch die Abhängigkeiten an.
- Für Paketinstallation muss die Umgebung Paketquellen erreichen können. Falls Codex eingeschränkten Internetzugriff anbietet, die benötigte Paketinstallation ermöglichen; pauschaler Vollzugriff ist keine fachliche Voraussetzung.
- Für diesen Auftrag keine GitHub Actions, automatische Reviews oder Deployments einrichten.
- Noch kein Hosting, keine Domain, keine DATEV-Zugangsdaten, kein Outlook-/HRworks-Token und kein OpenAI-API-Schlüssel erforderlich.

## 6. Codex starten
Den vollständigen Inhalt von docs/ERSTER_CODEX_AUFTRAG.md in eine neue Codex-Aufgabe kopieren und absenden. Die Aufgabe soll Code erzeugen, die Anwendung starten, fachliche Tests ausführen und README ergänzen.

## 7. Ergebnis prüfen
- Änderungen bzw. Pull Request öffnen.
- Prüfen, ob Start- und Testbefehle dokumentiert sind und die Checks tatsächlich ausgeführt wurden.
- Beispielrechnung aus docs/ABNAHME.md prüfen und Ansichten ansehen.
- Demo-Funktionen und noch fehlende Schnittstellen müssen klar bezeichnet sein.
- Wenn passend, Pull Request in den Standardbranch übernehmen.
- Bei Rückfragen oder Fehlern Ergebnistext und Link/Screenshot zur weiteren Prüfung bereitstellen.

## Späterer Betrieb
GitHub speichert Quellcode und Änderungshistorie. Der gemeinsame Anwendungsserver wird gesondert festgelegt. Für den produktiven Teamzugriff kommen serverseitige Rechte, Anmeldung, Sicherung und echte Datenanbindungen hinzu. Die erste Entwicklungsrunde kann vorher vollständig mit Demodaten erfolgen.

## Offizielle Hinweise
- https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository
- https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository
- https://developers.openai.com/codex/cloud
