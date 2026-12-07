"""
Schritt 3: Karten der Zweitstimmenergebnisse

Was dieses Skript macht:
- Es verbindet die aufbereitete Tabelle (02_aufbereiten.py) mit den
  Wahlkreisumrissen (01_laden.py) über die Wahlkreisnummer.
- Es zeichnet vier Abbildungen und speichert sie in output/figures:
    1. spd_anteil_2021.png       SPD-Anteil 2021 (umgerechnet)
    2. spd_anteil_2025.png       SPD-Anteil 2025 (gleiche Skala wie 2021)
    3. spd_veraenderung.png      SPD-Veränderung 2021 -> 2025
    4. vergleich_veraenderung.png  Veränderung aller Parteien im Vergleich
                                   (gemeinsame Skala) plus BSW-Anteil 2025

Festgelegte Gestaltung (von Kemal entschieden):
- Parteifarben (gängige Farben, nicht unbedingt die offiziellen Farbcodes).
  Anteile: Parteifarbe von hell (wenig) nach dunkel (viel).
  Veränderungen in der Vergleichstafel: Gewinn in der Parteifarbe,
  Verlust in einem neutralen Braun, je dunkler, desto größer.
  Ausnahme SPD-Einzelkarte: Die SPD hat überall verloren, daher dort
  Rot mit "dunkler = größerer Verlust".
- In der Vergleichstafel eine gemeinsame Skala für alle Parteien.
- Gleich breite Klassen mit runden Grenzen.
- Ausschnittkarten für Berlin, Hamburg und München, Landesgrenzen als Linien.

Aufruf aus dem Projektordner (nach 01 und 02):
    .venv/bin/python src/03_karten.py
"""

from pathlib import Path

import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch, Rectangle

matplotlib.use("Agg")  # Bilder nur speichern, kein Fenster öffnen

PROJEKT = Path(__file__).resolve().parent.parent
DATEN = PROJEKT / "data" / "processed"
BILDER = PROJEKT / "output" / "figures"

QUELLE = ("Quelle: © Die Bundeswahlleiterin, Wiesbaden 2025, Datenlizenz Deutschland – "
          "Namensnennung – Version 2.0. Ergebnisse 2021 umgerechnet auf die Wahlkreise 2025.\n"
          "Anteile an den gültigen Zweitstimmen.\n"
          "Geometrie (generalisiert): © Die Bundeswahlleiterin, Statistisches Bundesamt, "
          "Wiesbaden 2024, Wahlkreiskarte für die Wahl zum 21. Deutschen Bundestag.\n"
          "Grundlage der Geoinformationen © Geobasis-DE / BKG 2024 (Datenlizenz "
          "Deutschland Namensnennung 2.0 - https://www.govdata.de/dl-de/by-2-0).")
# Der Wortlaut des Geometrie-Vermerks ist von der Quellseite vorgegeben
# (Fußnote 1, siehe data/QUELLEN.md) und muss auf jeder Karte stehen.

# --- Farben -------------------------------------------------------------------
TEXT = "#191919"
TEXT_HELL = "#666666"
GRENZE_LAND = "#474747"
GRENZE_WK = "#ffffff"
KEINE_ANGABE = "#d9d9d9"

# SPD-Anteil (8 Klassen): Rot von hell nach dunkel.
SPD_STUFEN = ["#fde0dd", "#fcbba1", "#fc9272", "#fb6a4a",
              "#ef3b2c", "#cb181d", "#a50f15", "#67000d"]
# SPD-Veränderung (5 Klassen von −20 bis 0): dunkler = größerer Verlust.
SPD_VERLUST = ["#67000d", "#a50f15", "#ef3b2c", "#fc9272", "#fde0dd"]
# BSW-Anteil (5 Klassen): Lila von hell nach dunkel.
BSW_STUFEN = ["#f1dde8", "#d9a3c0", "#b8618f", "#792351", "#4d1533"]

# Gewinne je Partei in vier Stufen der Parteifarbe (0–5, 5–10, 10–15, 15–20).
GEWINN = {
    "CDU_CSU": ["#d9d9d9", "#a6a6a6", "#5c5c5c", "#1a1a1a"],   # Schwarz
    "AfD": ["#cceffa", "#80cff0", "#33b1e6", "#0077a8"],       # Hellblau
    "SPD": ["#fbd0d2", "#f2787f", "#e3000f", "#8f0009"],       # Rot
    "GRUENE": ["#d3eed8", "#8fd19c", "#46a95a", "#1b6b2d"],    # Grün
    "LINKE": ["#f5d6e4", "#e293b8", "#c8508a", "#8c1f54"],     # Magenta
    "FDP": ["#fff9b3", "#ffef4d", "#e6c800", "#a68f00"],       # Gelb
    "FW": ["#fde6b3", "#f9c65c", "#e09200", "#9e6600"],        # Orange
    "Sonstige": ["#e6e6e6", "#bdbdbd", "#8c8c8c", "#595959"],  # Grau
}
# Verluste für alle Parteien gleich in Braun (−20 … 0: dunkel -> hell).
# Braun ist keine Parteifarbe und lässt sich auch vom Grau/Schwarz der
# CDU/CSU und der Sonstigen unterscheiden.
VERLUST = ["#6b4a2b", "#9a7652", "#c9a982", "#efe1cc"]


def zahl(x):
    """Zahl in deutscher Schreibweise ohne unnötige Nachkommastellen."""
    text = f"{x:g}".replace("-", "−")
    return text.replace(".", ",")


def legende(ax, grenzen, farben, titel, einheit, leer=False, ncol=4):
    """Legende mit einem Kästchen je Klasse, z. B. "10 bis 15 %"."""
    eintraege = [Patch(facecolor=f, edgecolor="none",
                       label=f"{zahl(a)} bis {zahl(b)} {einheit}")
                 for a, b, f in zip(grenzen[:-1], grenzen[1:], farben)]
    if leer:
        eintraege.append(Patch(facecolor=KEINE_ANGABE, edgecolor="none",
                               hatch="////", label="keine Landesliste 2021"))
    ax.legend(handles=eintraege, title=titel, loc="upper center",
              bbox_to_anchor=(0.5, -0.01), ncol=ncol, frameon=False,
              fontsize=8, title_fontsize=9, labelcolor=TEXT_HELL,
              handlelength=1.4, columnspacing=1.0)


def zeichne(ax, karte, spalte, grenzen, farben, laender):
    """Füllt die Wahlkreise nach Klassen ein und zeichnet die Landesgrenzen."""
    cmap = ListedColormap(farben)
    norm = BoundaryNorm(grenzen, cmap.N)
    karte.plot(ax=ax, column=spalte, cmap=cmap, norm=norm,
               edgecolor=GRENZE_WK, linewidth=0.15,
               missing_kwds={"color": KEINE_ANGABE, "hatch": "////",
                             "edgecolor": GRENZE_WK, "linewidth": 0.15})
    laender.boundary.plot(ax=ax, color=GRENZE_LAND, linewidth=0.5)
    ax.set_axis_off()


# Ausschnitte: Welche Wahlkreise bilden die Stadt?
def stadt_ausschnitte(karte):
    return {
        "Berlin": karte[karte["land_nr"] == 11],
        "Hamburg": karte[karte["land_nr"] == 2],
        # nur die Stadtwahlkreise, nicht München-Land
        "München": karte[karte["wahlkreis_name"].str.startswith("München-")
                         & (karte["wahlkreis_name"] != "München-Land")],
    }


def karte_mit_ausschnitten(karte, laender, spalte, grenzen, farben,
                           titel, legenden_titel, einheit, datei):
    """Deutschlandkarte links, drei Stadtausschnitte rechts."""
    fig = plt.figure(figsize=(9, 9.6))
    haupt = fig.add_axes([0.02, 0.13, 0.62, 0.78])
    zeichne(haupt, karte, spalte, grenzen, farben, laender)

    for i, (stadt, gebiet) in enumerate(stadt_ausschnitte(karte).items()):
        # Kleine, weit entfernte Teilflächen (z. B. die Hamburger Inseln in
        # der Nordsee) würden den Ausschnitt riesig machen. Deshalb zählen
        # für den Ausschnitt nur Teilflächen ab 5 km² (Fläche in m²).
        teile = gebiet.explode(index_parts=False)
        x0, y0, x1, y1 = teile[teile.area >= 5e6].total_bounds
        rand = 0.08 * max(x1 - x0, y1 - y0)
        x0, y0, x1, y1 = x0 - rand, y0 - rand, x1 + rand, y1 + rand
        # Rahmen auf der Hauptkarte zeigt, wo der Ausschnitt liegt.
        haupt.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                                  edgecolor=TEXT, linewidth=0.6))
        ax = fig.add_axes([0.67, 0.66 - i * 0.27, 0.30, 0.22])
        zeichne(ax, karte, spalte, grenzen, farben, laender)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_title(stadt, fontsize=9, color=TEXT, loc="left")
        # Rahmen um den Ausschnitt
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                               edgecolor=TEXT, linewidth=0.6))

    fig.suptitle(titel, x=0.02, y=0.975, ha="left", fontsize=13, color=TEXT)
    # Bis zu 5 Klassen passen in eine Zeile, sonst zwei Zeilen à 4.
    legende(haupt, grenzen, farben, legenden_titel, einheit,
            ncol=len(farben) if len(farben) <= 5 else 4)
    fig.text(0.02, 0.015, QUELLE, fontsize=6.5, color=TEXT_HELL, va="bottom")
    fig.savefig(BILDER / datei, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"  gespeichert: output/figures/{datei}")


def vergleichstafel(karte, laender):
    """Kleine Karten: Veränderung je Partei mit gemeinsamer Skala,
    dazu der BSW-Anteil 2025 (2021 nicht angetreten)."""
    parteien = [("CDU_CSU", "CDU/CSU"), ("AfD", "AfD"), ("SPD", "SPD"),
                ("GRUENE", "GRÜNE"), ("LINKE", "Die Linke"), ("FDP", "FDP"),
                ("FW", "FREIE WÄHLER"), ("Sonstige", "Sonstige")]
    grenzen_diff = [-20, -15, -10, -5, 0, 5, 10, 15, 20]

    fig, achsen = plt.subplots(3, 3, figsize=(10, 14.5))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.14,
                        wspace=0.02, hspace=0.38)
    for ax, (kurz, name) in zip(achsen.flat, parteien):
        # Verlust braun, Gewinn in der Parteifarbe, gleiche Grenzen.
        farben_diff = VERLUST + GEWINN[kurz]
        zeichne(ax, karte, f"{kurz}_diff", grenzen_diff, farben_diff, laender)
        ax.set_title(name, fontsize=10, color=TEXT, loc="left")
        # Kleine Legende je Karte: die vier Gewinnstufen dieser Partei.
        legende(ax, grenzen_diff[4:], GEWINN[kurz], "Gewinn", "", ncol=4)
        leg = ax.get_legend()
        leg.set_bbox_to_anchor((0.5, 0.0))
        for text in leg.get_texts():
            text.set_fontsize(6.5)
        leg.get_title().set_fontsize(7)

    # Letztes Feld: BSW-Anteil 2025 mit eigener Skala (keine Veränderung)
    ax = achsen.flat[-1]
    grenzen_bsw = [0, 3, 6, 9, 12, 15]
    zeichne(ax, karte, "BSW_2025", grenzen_bsw, BSW_STUFEN, laender)
    ax.set_title("BSW: Anteil 2025\n(2021 nicht angetreten)", fontsize=10,
                 color=TEXT, loc="left")
    legende(ax, grenzen_bsw, BSW_STUFEN, "BSW-Anteil 2025", "%", ncol=1)
    ax.get_legend().set_bbox_to_anchor((0.5, -0.02))

    # Gemeinsame Legende für die acht Veränderungskarten
    leg_ax = fig.add_axes([0.0, 0.035, 0.66, 0.06])
    leg_ax.set_axis_off()
    legende(leg_ax, grenzen_diff[:5], VERLUST,
            "Veränderung 2021 → 2025 in Prozentpunkten (gleiche Grenzen für alle Parteien)\n"
            "Verlust: Braun für alle Parteien. Gewinn: Parteifarbe, Stufen unter jeder Karte.",
            "", leer=True, ncol=5)
    leg_ax.get_legend().set_bbox_to_anchor((0.5, 1.0))

    fig.suptitle("Veränderung der Zweitstimmenanteile 2021 → 2025 je Wahlkreis",
                 x=0.01, y=0.975, ha="left", fontsize=13, color=TEXT)
    fig.text(0.01, 0.005, QUELLE, fontsize=6.5, color=TEXT_HELL, va="bottom")
    fig.savefig(BILDER / "vergleich_veraenderung.png", dpi=300, facecolor="white")
    plt.close(fig)
    print("  gespeichert: output/figures/vergleich_veraenderung.png")


def main():
    tabelle = pd.read_csv(DATEN / "zweitstimmen_wahlkreise.csv")
    geo = gpd.read_file(DATEN / "wahlkreise.gpkg")
    karte = geo.merge(tabelle, left_on="WKR_NR", right_on="wahlkreis_nr",
                      how="left", validate="one_to_one")

    # Kontrolle aus der CLAUDE.md: 299 Flächen, keine fehlenden Werte.
    # Erlaubte Lücken: GRÜNE 2021 im Saarland (keine Landesliste) und
    # BSW 2021 (nicht angetreten). Die BSW-Spalten für 2021 gibt es gar nicht.
    erlaubt = {"GRUENE_2021", "GRUENE_diff"}
    fehlend = karte.drop(columns=list(erlaubt)).isna().sum()
    if len(karte) != 299 or fehlend.sum() > 0:
        raise SystemExit(f"KONTROLLE FEHLGESCHLAGEN: {len(karte)} Flächen, "
                         f"fehlende Werte: {fehlend[fehlend > 0].to_dict()}")
    print("  ok: 299 Flächen, keine fehlenden Werte (außer GRÜNE 2021 im Saarland)")

    # Landesgrenzen: Wahlkreise eines Landes zu einer Fläche zusammenfassen.
    laender = karte.dissolve(by="LAND_NR")

    BILDER.mkdir(parents=True, exist_ok=True)
    grenzen_anteil = [5, 10, 15, 20, 25, 30, 35, 40, 45]
    for jahr in ("2021", "2025"):
        zusatz = " (umgerechnet auf die Wahlkreise 2025)" if jahr == "2021" else ""
        karte_mit_ausschnitten(
            karte, laender, f"SPD_{jahr}", grenzen_anteil, SPD_STUFEN,
            f"SPD: Zweitstimmenanteil {jahr} je Wahlkreis{zusatz}",
            f"SPD-Anteil {jahr} (gleiche Skala für 2021 und 2025)", "%",
            f"spd_anteil_{jahr}.png")

    # SPD-Veränderung: überall Verlust, daher Rot mit
    # "dunkler = größerer Verlust", in 4-Punkte-Schritten von −20 bis 0.
    karte_mit_ausschnitten(
        karte, laender, "SPD_diff", [-20, -16, -12, -8, -4, 0], SPD_VERLUST,
        "SPD: Veränderung des Zweitstimmenanteils 2021 → 2025 je Wahlkreis",
        "Veränderung in Prozentpunkten (dunkler = größerer Verlust)", "",
        "spd_veraenderung.png")

    vergleichstafel(karte, laender)


if __name__ == "__main__":
    main()
