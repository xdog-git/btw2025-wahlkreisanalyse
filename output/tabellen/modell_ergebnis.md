# Regressionsmodell: SPD-Veränderung 2021 → 2025

Erklärt wird die Veränderung des SPD-Zweitstimmenanteils in Prozentpunkten.
Alle Merkmale außer der Region sind standardisiert. Ein Koeffizient gibt an, um
wie viele Prozentpunkte die Veränderung im Schnitt anders ausfällt, wenn das
Merkmal um eine Standardabweichung höher ist und alle anderen Merkmale gleich
sind. Negative Werte bedeuten einen größeren Verlust.

Die Region ist im Vergleich zu West angegeben. Standardfehler geclustert nach
Wahlkreisen mit gemeinsamen Strukturwerten (Städte und Kreise laut Fußnoten der
Bundeswahlleiterin).

- Hauptmodell: n = 299, R² = 0,908
- Kontrolllauf ohne Wahlkreise mit geteilten Strukturwerten: n = 248, R² = 0,921
  (alle Berliner Wahlkreise fallen dabei weg, daher dort kein Wert für Berlin)

| Merkmal | Koeffizient | 95-%-Intervall | p-Wert | ohne geteilte WK | VIF |
|---|---|---|---|---|---|
| Region Ost (statt West) | −4,73 | −5,23 bis −4,22 | 0,000 | −4,32 | 2,8 |
| Region Berlin (statt West) | −2,19 | −2,63 bis −1,75 | 0,000 | – | 1,5 |
| SPD-Anteil 2021 (Kontrolle) | −2,05 | −2,28 bis −1,81 | 0,000 | −1,89 | 2,5 |
| Anteil 60 Jahre und älter | −0,61 | −0,90 bis −0,33 | 0,000 | −0,75 | 5,4 |
| Verfügbares Einkommen je EW | 0,21 | 0,04 bis 0,38 | 0,018 | 0,39 | 2,8 |
| Arbeitslosenquote | 0,07 | −0,20 bis 0,33 | 0,619 | 0,02 | 5,4 |
| Schulabgänger mit Hochschulreife | 0,24 | −0,07 bis 0,56 | 0,126 | 0,00 | 2,7 |
| Beschäftigte Produzierendes Gewerbe | −0,35 | −0,50 bis −0,20 | 0,000 | −0,39 | 2,5 |
| Bevölkerungsdichte (log) | 0,81 | 0,51 bis 1,12 | 0,000 | 1,06 | 7,0 |
| Ausländeranteil | −0,59 | −0,87 bis −0,31 | 0,000 | −0,80 | 5,8 |

Die Ergebnisse beschreiben Gebiete, nicht Personen. Sie zeigen Zusammenhänge,
keine Ursachen.
