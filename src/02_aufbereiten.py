"""
Schritt 2: Zweitstimmenergebnisse 2021 und 2025 je Wahlkreis aufbereiten

Was dieses Skript macht:
- Es nimmt die von 01_laden.py eingelesenen Ergebnisse 2025 (btw25_kerg2.csv).
  Diese Datei enthält für jede Partei auch das Ergebnis 2021, umgerechnet auf
  die Wahlkreise 2025 (Spalte "VorpAnzahl"). Die Zuordnung der Parteien
  zwischen 2021 und 2025 hat die Bundeswahlleiterin selbst vorgenommen.
- Es berechnet je Wahlkreis die Zweitstimmenanteile 2021 und 2025 und die
  Veränderung in Prozentpunkten.
- Es erstellt eine Tabelle mit einer Zeile je Wahlkreis.

Festgelegte Regeln (von Kemal entschieden):
1. Werte 2021 aus kerg2 ("VorpAnzahl"), Gegenprobe mit der Umrechnungsdatei.
2. Maß: Anteil an den gültigen Zweitstimmen, Veränderung in Prozentpunkten.
3. Einzeln aufbereitet werden alle Parteien mit mindestens 1 Prozent der
   gültigen Zweitstimmen bundesweit 2025. Alle anderen = "Sonstige".
4. CDU und CSU werden zu "CDU/CSU" zusammengefasst (in jedem Wahlkreis tritt
   nur eine der beiden an).
5. Eine Partei, die 2021 nicht angetreten ist (BSW), bekommt nur den Anteil
   2025, keinen Wert 2021 und keine Veränderung.
6. Gab es in einem Wahlkreis in einem Jahr keine Landesliste einer Partei,
   bleiben Anteil und Veränderung leer (nicht 0).

Aufruf aus dem Projektordner (nach 01_laden.py):
    .venv/bin/python src/02_aufbereiten.py
"""

from pathlib import Path

import pandas as pd

PROJEKT = Path(__file__).resolve().parent.parent
DATEN = PROJEKT / "data" / "processed"

ANZAHL_WAHLKREISE = 299
SCHWELLE_PROZENT = 1.0  # Regel 3

# Kurze Spaltennamen für die Ergebnistabelle (ohne Leerzeichen).
KURZNAMEN = {
    "CDU/CSU": "CDU_CSU",
    "GRÜNE": "GRUENE",
    "Die Linke": "LINKE",
    "FREIE WÄHLER": "FW",
}


def pruefen(bedingung, meldung):
    """Bricht mit einer verständlichen Meldung ab, wenn eine Kontrolle
    nicht erfüllt ist. Sonst wird sie als bestanden ausgegeben."""
    if not bedingung:
        raise SystemExit(f"KONTROLLE FEHLGESCHLAGEN: {meldung}")
    print(f"  ok: {meldung}")


def main():
    lang = pd.read_csv(DATEN / "ergebnisse_2025_lang.csv")

    # --- Grunddaten je Wahlkreis ---------------------------------------------
    # Wahlberechtigte und Wählende haben keine Stimmenart (Stimme ist leer),
    # gültige Stimmen nehmen wir für die Zweitstimme (Stimme = 2).
    def system_wert(gruppe, stimme, spalte):
        auswahl = lang[lang["Gruppenname"] == gruppe]
        auswahl = auswahl[auswahl["Stimme"].isna()] if stimme is None \
            else auswahl[auswahl["Stimme"] == stimme]
        return auswahl.set_index("Gebietsnummer")[spalte]

    wk = (lang.drop_duplicates("Gebietsnummer")
          .set_index("Gebietsnummer")[["Gebietsname", "UegGebietsnummer"]]
          .rename(columns={"Gebietsname": "wahlkreis_name",
                           "UegGebietsnummer": "land_nr"}))
    wk.index.name = "wahlkreis_nr"

    for jahr, spalte in (("2025", "Anzahl"), ("2021", "VorpAnzahl")):
        wk[f"wahlberechtigte_{jahr}"] = system_wert("Wahlberechtigte", None, spalte)
        wk[f"waehlende_{jahr}"] = system_wert("Wählende", None, spalte)
        wk[f"gueltige_{jahr}"] = system_wert("Gültige", 2, spalte)
        # Wahlbeteiligung = Wählende je 100 Wahlberechtigte
        wk[f"wahlbeteiligung_{jahr}"] = (
            100 * wk[f"waehlende_{jahr}"] / wk[f"wahlberechtigte_{jahr}"])

    # --- Zweitstimmen der Parteien -------------------------------------------
    parteien = lang[(lang["Gruppenart"] == "Partei") & (lang["Stimme"] == 2)].copy()

    # Regel 4: CDU und CSU unter einem gemeinsamen Namen.
    parteien["Gruppenname"] = parteien["Gruppenname"].replace(
        {"CDU": "CDU/CSU", "CSU": "CDU/CSU"})

    # Stimmen je Wahlkreis und Partei als breite Tabelle
    # (Zeilen = Wahlkreise, Spalten = Parteien). min_count=1 sorgt dafür,
    # dass "keine Angabe" leer bleibt und nicht zu 0 wird (Regel 6).
    def stimmen(spalte):
        return parteien.pivot_table(index="Gebietsnummer", columns="Gruppenname",
                                    values=spalte, aggfunc=lambda s: s.sum(min_count=1))

    stimmen_2025 = stimmen("Anzahl")
    stimmen_2021 = stimmen("VorpAnzahl")

    # Regel 3: bundesweiter Anteil 2025 je Partei, Auswahl ab 1 Prozent.
    bund_anteil = 100 * stimmen_2025.sum() / wk["gueltige_2025"].sum()
    auswahl = bund_anteil[bund_anteil >= SCHWELLE_PROZENT].sort_values(ascending=False)
    print("Einzeln aufbereitete Parteien (bundesweiter Anteil 2025):")
    for partei, anteil in auswahl.items():
        print(f"  {partei:15} {anteil:5.2f} %")

    # --- Kontrolle: 2021-Werte aus kerg2 = Umrechnungsdatei ------------------
    print("Gegenprobe 2021 mit der Umrechnungsdatei")
    umr = pd.read_csv(DATEN / "ergebnisse_2021_umgerechnet.csv").set_index("Wkr-Nr.")
    umr_spalte = {"Die Linke": "DIE LINKE"}  # dort anders geschrieben
    for partei in auswahl.index:
        if partei == "BSW":
            continue  # 2021 nicht angetreten
        if partei == "CDU/CSU":
            vergleich = umr["CDU (Zweitstimmen)"] + umr["CSU (Zweitstimmen)"]
        else:
            vergleich = umr[f"{umr_spalte.get(partei, partei)} (Zweitstimmen)"]
        kerg2 = stimmen_2021[partei].reindex(wk.index)
        vergleich = vergleich.reindex(wk.index)
        # Leere Zelle in kerg2 entspricht 0 Stimmen in der Umrechnungsdatei.
        gleich = (kerg2 == vergleich) | (kerg2.isna() & (vergleich.fillna(0) == 0))
        pruefen(gleich.all(), f"{partei}: alle {ANZAHL_WAHLKREISE} Wahlkreise gleich")
    pruefen((wk["gueltige_2021"] == umr["Gültig (Zweitstimmen)"].reindex(wk.index)).all(),
            "gültige Zweitstimmen 2021 gleich")

    # --- Anteile und Veränderung je Partei ------------------------------------
    for partei in auswahl.index:
        name = KURZNAMEN.get(partei, partei)
        wk[f"{name}_2025"] = 100 * stimmen_2025[partei] / wk["gueltige_2025"]
        if partei in stimmen_2021 and stimmen_2021[partei].notna().any():
            wk[f"{name}_2021"] = 100 * stimmen_2021[partei] / wk["gueltige_2021"]
            wk[f"{name}_diff"] = wk[f"{name}_2025"] - wk[f"{name}_2021"]
        else:
            print(f"  Hinweis: {partei} hat keine Werte für 2021 (Regel 5).")

    # Sonstige = alle gültigen Stimmen minus die einzeln aufbereiteten Parteien.
    # Hier zählt eine fehlende Landesliste als 0 Stimmen, denn es geht nur
    # um den verbleibenden Rest.
    for jahr, tabelle in (("2025", stimmen_2025), ("2021", stimmen_2021)):
        # reindex: Parteien ohne jeden Wert in diesem Jahr (BSW 2021) fehlen
        # in der Tabelle und werden hier als leere Spalte ergänzt.
        einzeln = tabelle.reindex(columns=auswahl.index)
        rest = wk[f"gueltige_{jahr}"] - einzeln.fillna(0).sum(axis=1)
        wk[f"Sonstige_{jahr}"] = 100 * rest / wk[f"gueltige_{jahr}"]
    wk["Sonstige_diff"] = wk["Sonstige_2025"] - wk["Sonstige_2021"]

    # --- Kontrollen -----------------------------------------------------------
    print("Kontrollen")
    pruefen(len(wk) == ANZAHL_WAHLKREISE, f"{ANZAHL_WAHLKREISE} Wahlkreise")
    for jahr in ("2025", "2021"):
        spalten = [s for s in wk.columns if s.endswith(f"_{jahr}")
                   and s.split("_")[0] not in ("wahlberechtigte", "waehlende",
                                               "gueltige", "wahlbeteiligung")]
        summe = wk[spalten].fillna(0).sum(axis=1)
        pruefen(((summe - 100).abs() < 1e-6).all(),
                f"Anteile {jahr} ergeben je Wahlkreis 100 % "
                f"(min {summe.min():.6f}, max {summe.max():.6f})")
        pruefen((wk[f"Sonstige_{jahr}"] >= 0).all(), f"Sonstige {jahr} nie negativ")

    leer = wk.filter(like="_diff").isna().sum()
    for spalte, anzahl in leer[leer > 0].items():
        nummern = wk.index[wk[spalte].isna()].tolist()
        print(f"  Hinweis: {spalte} leer in {anzahl} Wahlkreisen {nummern} (Regel 6)")

    wk.to_csv(DATEN / "zweitstimmen_wahlkreise.csv")
    print(f"Gespeichert: data/processed/zweitstimmen_wahlkreise.csv "
          f"({len(wk)} Zeilen, {wk.shape[1]} Spalten)")


if __name__ == "__main__":
    main()
