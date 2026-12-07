"""
Schritt 1: Rohdaten einlesen und prüfen

Was dieses Skript macht:
- Es liest die vier Rohdateien der Bundeswahlleiterin aus data/raw ein,
  die wir für die Analyse brauchen.
- Es behält nur die Zeilen der 299 Wahlkreise (Länder- und Bundessummen
  werden nur zur Kontrolle benutzt und dann weggelassen).
- Es prüft die Kontrollwerte aus der CLAUDE.md, soweit sie schon beim
  Einlesen prüfbar sind, und bricht bei einer Abweichung mit einer
  Fehlermeldung ab.
- Es speichert die eingelesenen Tabellen in data/processed.

Was dieses Skript NICHT macht:
- Es verändert keine Werte, rechnet nichts um und wählt keine Parteien
  oder Merkmale aus. Das passiert erst in 02_aufbereiten.py.
- Es verändert nichts in data/raw.

Aufruf aus dem Projektordner:
    .venv/bin/python src/01_laden.py
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd

# --- Ordner -----------------------------------------------------------------
# Der Projektordner ist der Ordner über "src". So funktioniert das Skript
# unabhängig davon, aus welchem Ordner man es startet.
PROJEKT = Path(__file__).resolve().parent.parent
ROH = PROJEKT / "data" / "raw"
AUSGABE = PROJEKT / "data" / "processed"

ANZAHL_WAHLKREISE = 299

# Alle CSV-Dateien der Bundeswahlleiterin haben denselben Grundaufbau:
# - Zeichenkodierung UTF-8 mit "BOM" (ein unsichtbares Zeichen am Dateianfang,
#   das "utf-8-sig" automatisch entfernt)
# - Semikolon als Trennzeichen zwischen den Spalten
# - Komma als Dezimalzeichen (deutsche Schreibweise, z. B. 9,8)
CSV_EINSTELLUNGEN = {"sep": ";", "encoding": "utf-8-sig", "decimal": ","}


def pruefen(bedingung, meldung):
    """Bricht das Skript mit einer verständlichen Meldung ab, wenn eine
    Kontrolle nicht erfüllt ist. Sonst wird die Kontrolle als bestanden
    ausgegeben."""
    if not bedingung:
        raise SystemExit(f"KONTROLLE FEHLGESCHLAGEN: {meldung}")
    print(f"  ok: {meldung}")


# --- 1. Ergebnisse 2025 (btw25_kerg2.csv) ------------------------------------
def lade_ergebnisse_2025():
    """Ergebnisse 2025 im "langen" Format: eine Zeile je Gebiet, Partei
    (bzw. Gruppe wie "Gültige") und Stimme (1 = Erststimme, 2 = Zweitstimme)."""
    print("Ergebnisse 2025 (btw25_kerg2.csv)")

    # Die ersten 9 Zeilen sind Vorspann (Copyright, Stand usw.),
    # Zeile 10 enthält die Spaltennamen.
    df = pd.read_csv(
        ROH / "btw25_kerg2.csv",
        skiprows=9,
        dtype={"Gebietsnummer": "Int64", "UegGebietsnummer": "string",
               "Stimme": "Int64", "Anzahl": "Int64", "VorpAnzahl": "Int64"},
        **CSV_EINSTELLUNGEN,
    )

    wk = df[df["Gebietsart"] == "Wahlkreis"].copy()
    bund = df[df["Gebietsart"] == "Bund"]

    pruefen(wk["Gebietsnummer"].nunique() == ANZAHL_WAHLKREISE,
            f"{ANZAHL_WAHLKREISE} verschiedene Wahlkreise")

    # Kontrolle: Die gültigen Zweitstimmen aller Wahlkreise zusammen müssen
    # die Bundessumme ergeben, die in derselben Datei steht.
    def gueltige_zweitstimmen(tabelle):
        auswahl = tabelle[(tabelle["Gruppenname"] == "Gültige")
                          & (tabelle["Stimme"] == 2)]
        return auswahl["Anzahl"].sum()

    summe_wk = gueltige_zweitstimmen(wk)
    summe_bund = gueltige_zweitstimmen(bund)
    pruefen(summe_wk == summe_bund,
            f"Summe gültige Zweitstimmen der Wahlkreise = Bundessumme der Datei "
            f"({summe_wk:,} = {summe_bund:,})".replace(",", "."))
    return wk


# --- 2. Ergebnisse 2021, umgerechnet auf die Wahlkreise 2025 -----------------
def lade_ergebnisse_2021():
    """Ergebnisse 2021 im "breiten" Format: eine Zeile je Gebiet, je Partei
    zwei Spalten (Erst- und Zweitstimmen)."""
    print("Ergebnisse 2021 umgerechnet (btwkr25_umrechnung_btw21.csv)")
    datei = ROH / "btwkr25_umrechnung_btw21.csv"

    # Die Datei hat 5 Kommentarzeilen und danach ZWEI Kopfzeilen:
    #   Kopfzeile 1: Parteiname, z. B. "CDU"
    #   Kopfzeile 2: "Erststimmen" oder "Zweitstimmen" (bei den ersten
    #                Spalten leer)
    # pandas kann das nicht direkt, deshalb bauen wir die Spaltennamen selbst
    # zusammen, z. B. "CDU (Zweitstimmen)".
    zeilen = datei.read_text(encoding="utf-8-sig").splitlines()
    kopf_partei = zeilen[5].split(";")
    kopf_stimme = zeilen[6].split(";")
    namen = [f"{p} ({s})" if s else p for p, s in zip(kopf_partei, kopf_stimme)]

    df = pd.read_csv(datei, skiprows=7, header=None, names=namen,
                     dtype="string", **CSV_EINSTELLUNGEN)

    # Leere Zeilen am Dateiende entfernen.
    df = df.dropna(subset=["Wkr-Nr."])

    # Alle Spalten außer Land und Wahlkreisname sind Stimmenzahlen.
    # Leere Zellen bleiben leer (fehlender Wert), sie werden NICHT zu 0.
    for spalte in df.columns:
        if spalte not in ("Land", "Wahlkreisname"):
            df[spalte] = pd.to_numeric(df[spalte]).astype("Int64")

    # Beim Wahlkreis 16 steht im Original ein Leerzeichen am Namensende.
    # Wir entfernen überzählige Leerzeichen am Rand aller Namen.
    df["Wahlkreisname"] = df["Wahlkreisname"].str.strip()

    # Nummern 1–299 sind Wahlkreise, 901–916 Länder, 999 der Bund.
    wk = df[df["Wkr-Nr."].between(1, ANZAHL_WAHLKREISE)].copy()
    bund = df[df["Wkr-Nr."] == 999]

    pruefen(wk["Wkr-Nr."].nunique() == ANZAHL_WAHLKREISE,
            f"{ANZAHL_WAHLKREISE} verschiedene Wahlkreise")
    summe_wk = wk["Gültig (Zweitstimmen)"].sum()
    summe_bund = bund["Gültig (Zweitstimmen)"].iloc[0]
    pruefen(summe_wk == summe_bund,
            f"Summe gültige Zweitstimmen der Wahlkreise = Bundessumme der Datei "
            f"({summe_wk:,} = {summe_bund:,})".replace(",", "."))
    return wk


# --- 3. Strukturdaten -------------------------------------------------------
def lade_strukturdaten():
    """Strukturdaten: eine Zeile je Gebiet, 48 Merkmale plus Fußnoten."""
    print("Strukturdaten (btw2025_strukturdaten.csv)")

    # 8 Kommentarzeilen, dann eine Zeile mit Spaltennummern (die wir
    # überspringen), dann die Zeile mit den Spaltennamen.
    df = pd.read_csv(ROH / "btw2025_strukturdaten.csv", skiprows=9,
                     dtype={"Wahlkreis-Nr.": "Int64"}, **CSV_EINSTELLUNGEN)

    wk = df[df["Wahlkreis-Nr."].between(1, ANZAHL_WAHLKREISE)].copy()

    pruefen(wk["Wahlkreis-Nr."].nunique() == ANZAHL_WAHLKREISE,
            f"{ANZAHL_WAHLKREISE} verschiedene Wahlkreise")

    # Alle Merkmalsspalten (ohne Land, Nummer, Name und Fußnoten) müssen
    # Zahlen sein und dürfen keine Lücken haben.
    merkmale = [s for s in wk.columns
                if s not in ("Land", "Wahlkreis-Nr.", "Wahlkreis-Name", "Fußnoten")]
    pruefen(all(pd.api.types.is_numeric_dtype(wk[s]) for s in merkmale),
            f"alle {len(merkmale)} Merkmale als Zahlen eingelesen")
    pruefen(wk[merkmale].isna().sum().sum() == 0,
            "keine fehlenden Werte bei den Merkmalen")
    print(f"  Hinweis: {wk['Fußnoten'].notna().sum()} Wahlkreise haben eine "
          "Fußnote (z. B. Werte nur für die ganze Stadt).")
    return wk


# --- 4. Wahlkreisgeometrie ---------------------------------------------------
def lade_geometrie():
    """Umrisse der 299 Wahlkreise. geopandas liest das Shapefile direkt aus
    der ZIP-Datei, ohne sie zu entpacken."""
    print("Geometrie (btw25_geometrie_wahlkreise_shp.zip)")
    geo = gpd.read_file(f"zip://{ROH / 'btw25_geometrie_wahlkreise_shp.zip'}")

    pruefen(len(geo) == ANZAHL_WAHLKREISE and geo["WKR_NR"].nunique() == ANZAHL_WAHLKREISE,
            f"{ANZAHL_WAHLKREISE} Flächen mit verschiedenen Nummern")
    # EPSG:25832 ist das Koordinatensystem ETRS89 / UTM Zone 32N (Meter).
    pruefen(geo.crs.to_epsg() == 25832, "Koordinatensystem EPSG:25832")
    pruefen(geo.is_valid.all(), "alle Flächen geometrisch gültig")
    return geo


# --- Hauptteil ---------------------------------------------------------------
def main():
    erg25 = lade_ergebnisse_2025()
    erg21 = lade_ergebnisse_2021()
    struktur = lade_strukturdaten()
    geo = lade_geometrie()

    # Kontrolle über alle Dateien: überall dieselben Wahlkreisnummern?
    print("Abgleich zwischen den Dateien")
    nummern = set(erg25["Gebietsnummer"])
    pruefen(nummern == set(erg21["Wkr-Nr."]) == set(struktur["Wahlkreis-Nr."])
            == set(geo["WKR_NR"]),
            "alle vier Dateien enthalten dieselben Wahlkreisnummern")

    # Speichern. CSV mit Komma als Trennzeichen und Punkt als Dezimalzeichen
    # (internationaler Standard, lesbar für pandas und Tabellenprogramme).
    AUSGABE.mkdir(parents=True, exist_ok=True)
    erg25.to_csv(AUSGABE / "ergebnisse_2025_lang.csv", index=False)
    erg21.to_csv(AUSGABE / "ergebnisse_2021_umgerechnet.csv", index=False)
    struktur.to_csv(AUSGABE / "strukturdaten.csv", index=False)
    # Geometrie als GeoPackage: eine einzelne Datei statt mehrerer
    # Shapefile-Teile.
    geo.to_file(AUSGABE / "wahlkreise.gpkg", driver="GPKG")
    print(f"Gespeichert in {AUSGABE.relative_to(PROJEKT)}")


if __name__ == "__main__":
    main()
