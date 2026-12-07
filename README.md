# Wahlkreisanalyse Bundestagswahl 2025

## Fragestellung

Wie haben sich die Zweitstimmenergebnisse zwischen der Bundestagswahl 2021 und
der Bundestagswahl 2025 in den 299 Wahlkreisen verändert, und welche
Strukturmerkmale hängen damit zusammen? Im Mittelpunkt steht die SPD. Die
übrigen Parteien dienen als Vergleich.

![SPD: Veränderung des Zweitstimmenanteils 2021 → 2025](output/figures/spd_veraenderung.png)

## Daten und Quellen

Alle Daten stammen von der Bundeswahlleiterin und liegen unverändert in
`data/raw`. Quellseiten, Direktlinks, Abrufdatum und Prüfsummen stehen in
[data/QUELLEN.md](data/QUELLEN.md).

- Ergebnisse der Bundestagswahl 2025 nach Wahlkreisen (`btw25_kerg2.csv`)
- Ergebnisse 2021, umgerechnet auf die Wahlkreise 2025
  (`btwkr25_umrechnung_btw21.csv`)
- Strukturdaten der Wahlkreise 2025 (`btw2025_strukturdaten.csv`)
- Wahlkreisgeometrie 2025, generalisiert (`btw25_geometrie_wahlkreise_shp.zip`)

© Die Bundeswahlleiterin, Wiesbaden 2025 (Umrechnung 2021: Wiesbaden 2024).
Datenlizenz Deutschland – Namensnennung – Version 2.0
(https://www.govdata.de/dl-de/by-2-0). Quelle der Rohdaten der Strukturdaten
in den Spalten 35 bis 48: © Bundesagentur für Arbeit.

Wahlkreisgeometrie: © Die Bundeswahlleiterin, Statistisches Bundesamt,
Wiesbaden 2024, Wahlkreiskarte für die Wahl zum 21. Deutschen Bundestag.
Grundlage der Geoinformationen © Geobasis-DE / BKG 2024 (Datenlizenz
Deutschland Namensnennung 2.0 - https://www.govdata.de/dl-de/by-2-0).

## Methode

- Gemessen werden Anteile an den gültigen Zweitstimmen. Die Veränderung wird in
  Prozentpunkten angegeben.
- Die Werte 2021 sind die von der Bundeswahlleiterin auf die Wahlkreise 2025
  umgerechneten Ergebnisse.
- Einzeln betrachtet werden alle Parteien mit mindestens 1 Prozent bundesweit
  2025. CDU und CSU sind zusammengefasst. Das BSW ist 2021 nicht angetreten und
  hat deshalb nur einen Anteil 2025.
- Zusammenhänge zwischen Parteien werden mit Korrelationen über die Wahlkreise
  beschrieben, für ganz Deutschland sowie getrennt für West und Ost.
- Zusammenhänge mit Strukturmerkmalen werden mit einer linearen Regression
  geschätzt. Erklärt wird die SPD-Veränderung. Berücksichtigt werden der
  SPD-Anteil 2021, Alter, Einkommen, Arbeitslosigkeit, Schulabschlüsse,
  Beschäftigung im Produzierenden Gewerbe, Bevölkerungsdichte,
  Ausländeranteil und die Region (West, Ost, Berlin). Die Merkmale wurden vor
  der Auswertung festgelegt und sind standardisiert.
- Wahlkreise, die sich Strukturwerte einer Stadt oder eines Kreises teilen,
  werden bei der Berechnung der Unsicherheit als Gruppe behandelt. Ein
  Kontrolllauf ohne diese Wahlkreise prüft, ob sich die Ergebnisse ändern.

## Ergebnisse

Die SPD verlor zwischen 2021 und 2025 in allen 299 Wahlkreisen Zweitstimmenanteile,
und zwar zwischen 1,9 und 18,5 Prozentpunkte, am stärksten in Ostdeutschland.
In Wahlkreisen mit größeren SPD-Verlusten gewann die AfD im Schnitt stärker
hinzu, und das BSW erzielte dort höhere Anteile. Bei sonst gleichen Merkmalen
gingen ein höherer Anteil älterer Menschen, ein höherer Ausländeranteil und mehr
Beschäftigte im Produzierenden Gewerbe mit größeren Verlusten einher, eine
höhere Bevölkerungsdichte mit kleineren.

Karten, Streudiagramme und Tabellen liegen in `output/figures` und
`output/tabellen`. Das vollständige Modellergebnis steht in
[output/tabellen/modell_ergebnis.md](output/tabellen/modell_ergebnis.md).

## Grenzen

- Die Daten beschreiben Gebiete, nicht Personen. Wenn in einem Wahlkreis eine
  Partei verliert und eine andere gewinnt, folgt daraus nicht, dass Menschen
  von der einen zur anderen gewechselt sind (ökologischer Fehlschluss).
- Die Ergebnisse zeigen Zusammenhänge, keine Ursachen.
- In 51 Wahlkreisen gelten viele Strukturdaten nur für die ganze Stadt oder den
  ganzen Kreis, zum Beispiel in Berlin, Hamburg und München.
- Einige Merkmale hängen stark miteinander zusammen (Varianzinflationsfaktor
  über 5 bei Bevölkerungsdichte, Ausländeranteil, Arbeitslosigkeit und Alter).
  Ihre Einzelwerte sind deshalb mit Vorsicht zu lesen.
- Das Bildungsmerkmal beschreibt die Schulabschlüsse des Jahrgangs 2022, nicht
  den Bildungsstand der Wahlberechtigten.
- Manche Zusammenhänge kehren sich um, wenn man West und Ost getrennt
  betrachtet. Gesamtwerte allein können deshalb täuschen.
- Benachbarte Wahlkreise ähneln sich. Ein räumliches Modell wurde nicht
  geschätzt.
- Die Ergebnisse 2021 sind Umrechnungen. Wo keine passenden
  Briefwahlergebnisse vorlagen, hat die Bundeswahlleiterin geschätzt.

## Reproduzierbarkeit

Getestet mit Python 3.13.2. Aus dem Projektordner:

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python src/01_laden.py
    .venv/bin/python src/02_aufbereiten.py
    .venv/bin/python src/03_karten.py
    .venv/bin/python src/04_modell.py

Jedes Skript prüft Kontrollwerte und bricht bei einer Abweichung ab, zum
Beispiel 299 Wahlkreise je Datei und Zweitstimmenanteile, die je Wahlkreis
100 Prozent ergeben.

## Hinweis

Dieses Projekt ist mit Unterstützung eines KI-Agenten (Claude Code) entstanden.
Die methodischen Entscheidungen habe ich selbst getroffen. Alle Schritte sind im
Code kommentiert und in der Versionsgeschichte nachvollziehbar.
