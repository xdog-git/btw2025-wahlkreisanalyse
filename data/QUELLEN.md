# Quellen

Alle Rohdaten stammen von der Bundeswahlleiterin und liegen unverändert in `data/raw`.
Abgerufen am 07.12.2026, 17:12 Uhr. Die Prüfsumme (SHA-256) zeigt, dass eine Datei seit dem Download nicht verändert wurde.

Copyright-Vermerk (Wortlaut aus den Kopfzeilen der Dateien selbst):

- `btw25_kerg.csv`, `btw25_kerg2.csv`: „(c) Die Bundeswahlleiterin, Wiesbaden 2025“
- `btw2025_strukturdaten.csv`: „© Die Bundeswahlleiterin, Wiesbaden 2025“, zusätzlich „Quelle der Rohdaten der Spalten 35 bis 48: © Bundesagentur für Arbeit“
- `btwkr25_umrechnung_btw21.csv`: „(c) Die Bundeswahlleiterin, Wiesbaden 2024“
- Lizenz aller vier CSV-Dateien: „Datenlizenz Deutschland – Namensnennung – Version 2.0 (https://www.govdata.de/dl-de/by-2-0)“
- `btw25_geometrie_wahlkreise_shp.zip`: enthält keinen eigenen Vermerk in den Dateien. Laut Quellseite (Fußnote 1, geprüft am 07.12.2026) lautet der Vermerk: „© Die Bundeswahlleiterin, Statistisches Bundesamt, Wiesbaden 2024, Wahlkreiskarte für die Wahl zum 21. Deutschen Bundestag. Grundlage der Geoinformationen © Geobasis-DE / BKG 2024 (Datenlizenz Deutschland Namensnennung 2.0 - https://www.govdata.de/dl-de/by-2-0)“. Die Quellseite verlangt diesen Vermerk bei jeder Weiterverwendung in digitaler oder gedruckter Form, also auch auf den Karten.

| Datei | Inhalt | Quellseite | Direktlink | SHA-256 |
|---|---|---|---|---|
| `btw25_kerg.csv` | Ergebnisse 2025 nach Wahlkreisen, tabellarischer Aufbau | https://www.bundeswahlleiterin.de/bundestagswahlen/2025/ergebnisse.html | https://www.bundeswahlleiterin.de/dam/jcr/e4f0d19a-107e-4523-91cd-94c376c44bbd/btw25_kerg.csv | `31ab27391d5753a6a972936d436092879f5c9cca11570272cd72e3e272d16731` |
| `btw25_kerg2.csv` | Ergebnisse 2025 nach Wahlkreisen, flacher Aufbau | https://www.bundeswahlleiterin.de/bundestagswahlen/2025/ergebnisse.html | https://www.bundeswahlleiterin.de/dam/jcr/f49a47a1-735b-4e9b-b4e1-4c73cad2292e/btw25_kerg2.csv | `e50578aa1de317af5b65bea3525e081238db75c5e5485f258273de61aa82b7dd` |
| `btwkr25_umrechnung_btw21.csv` | Ergebnisse 2021, umgerechnet auf die Wahlkreise 2025 | https://www.bundeswahlleiterin.de/bundestagswahlen/2025/wahlkreiseinteilung/umgerechnete-ergebnisse.html | https://www.bundeswahlleiterin.de/dam/jcr/201df610-802b-4121-9e6b-5d04504df5c8/btwkr25_umrechnung_btw21.csv | `8464c9e630960428ff5bdd1525d6b02cebef8cfed427b6a9614d148299007ce8` |
| `btw2025_strukturdaten.csv` | Strukturdaten der Wahlkreise 2025 | https://www.bundeswahlleiterin.de/bundestagswahlen/2025/strukturdaten.html | https://www.bundeswahlleiterin.de/dam/jcr/181f9e38-38db-4f64-991c-8141dfa0f2cb/btw2025_strukturdaten.csv | `8f833507b7cb6c903d112c4b843d956d3ce2283ad3de8e165e6de942cf289ceb` |
| `btw25_geometrie_wahlkreise_shp.zip` | Wahlkreisgeometrie 2025, generalisiert, Shapefile, UTM32 | https://www.bundeswahlleiterin.de/bundestagswahlen/2025/wahlkreiseinteilung/downloads.html | https://www.bundeswahlleiterin.de/dam/jcr/aa735279-6f34-4222-b7e0-2d5192ee29c3/btw25_geometrie_wahlkreise_shp.zip | `92763f4e578d16ec01c7700270aebc6f683664dc7044b4712ccc39a4b914efee` |

## Verwendete Dateien

- Für die Ergebnisse 2025 wird `btw25_kerg2.csv` verwendet (flacher Aufbau mit einer Zeile je Gebiet, Partei und Stimme). Grund: nur eine Kopfzeile, Wahlkreise und Zweitstimmen lassen sich direkt herausfiltern.
- `btw25_kerg.csv` bleibt unverändert in `data/raw` liegen, wird aber nicht ausgewertet.

## Abgleich mit dem amtlichen Endergebnis

Geprüft am 07.12.2026 gegen die Ergebnisseite der Bundeswahlleiterin für Deutschland (https://www.bundeswahlleiterin.de/bundestagswahlen/2025/ergebnisse/bund-99.html, Stand „Endgültiges Ergebnis“). Verglichen wurden die Summen der 299 Wahlkreise aus `btw25_kerg2.csv` mit den Bundeswerten der Seite (Zweitstimmen): Wahlberechtigte, Wählende, ungültige und gültige Stimmen sowie alle 29 Parteien. Alle 33 Werte stimmen exakt überein, zum Beispiel 49.649.512 gültige Zweitstimmen.

## Hinweise der Quelle

- Umrechnung 2021: Wo für 2021 keine passenden Briefwahlergebnisse vorlagen, hat die Bundeswahlleiterin das Briefwahlergebnis in Abstimmung mit den Landeswahlleitungen geschätzt (siehe Quellseite).
