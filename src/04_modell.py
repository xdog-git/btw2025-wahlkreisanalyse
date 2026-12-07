"""
Schritt 4: Zusammenhänge beschreiben und ein Regressionsmodell schätzen

Teil 1: Welche Parteien sind dort stark, wo die SPD schwach ist?
- Korrelationen über die 299 Wahlkreise:
  SPD-Anteil 2025 mit den Anteilen 2025 der anderen Parteien und
  SPD-Veränderung mit den Veränderungen der anderen Parteien.
  Jeweils für alle Wahlkreise sowie getrennt für West und Ost.
- Streudiagramme, Ost, West und Berlin farblich unterschieden.
- WICHTIG: Das sind Zusammenhänge zwischen Gebieten. Sie zeigen nicht,
  dass Menschen von einer Partei zur anderen gewechselt sind.

Teil 2: Welche Strukturmerkmale hängen mit der SPD-Veränderung zusammen?
- Lineare Regression (OLS). Erklärt wird die SPD-Veränderung 2021 -> 2025
  in Prozentpunkten. Kontrolliert wird der SPD-Anteil 2021.
- Vorher festgelegte Merkmale, je eines pro Bereich (siehe MERKMALE).
- Alle erklärenden Merkmale sind standardisiert: Ein Koeffizient bedeutet
  "Veränderung in Prozentpunkten, wenn das Merkmal um eine
  Standardabweichung höher ist und alle anderen gleich bleiben".
- Region: West (Vergleichsgruppe), Ost (fünf ostdeutsche Länder), Berlin.
- In rund 50 Wahlkreisen gelten viele Strukturdaten nur für die ganze
  Stadt oder den ganzen Kreis. Diese Wahlkreise werden als Gruppen
  ("Cluster") behandelt, damit die Unsicherheit nicht unterschätzt wird.
  Zusätzlich ein Kontrolllauf ohne diese Wahlkreise.

Festgelegt von Kemal. Aufruf aus dem Projektordner (nach 01 und 02):
    .venv/bin/python src/04_modell.py
"""

import re
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor

matplotlib.use("Agg")

PROJEKT = Path(__file__).resolve().parent.parent
DATEN = PROJEKT / "data" / "processed"
BILDER = PROJEKT / "output" / "figures"
TABELLEN = PROJEKT / "output" / "tabellen"

QUELLE = ("Quelle: © Die Bundeswahlleiterin, Wiesbaden 2025, Datenlizenz Deutschland – "
          "Namensnennung – Version 2.0. Eigene Berechnung.")

OST = ["Brandenburg", "Mecklenburg-Vorpommern", "Sachsen", "Sachsen-Anhalt", "Thüringen"]

# Kurzname im Modell -> Spaltenname in den Strukturdaten
MERKMALE = {
    "alter_60plus": None,  # wird aus zwei Spalten addiert, siehe unten
    "einkommen": "Verfügbares Einkommen der privaten Haushalte 2021 (EUR je EW)",
    "arbeitslosigkeit": "Arbeitslosenquote November 2024 - insgesamt",
    "hochschulreife": "Schulabgänger/-innen allgemeinblldender Schulen 2022 - "
                      "mit allgemeiner und Fachhochschulreife (%)",
    "produz_gewerbe": "Sozialversicherungspflichtig Beschäftigte am 30.06.2023 - "
                      "Produzierendes Gewerbe (%)",
    "dichte_log": "Bevölkerungsdichte am 31.12.2023 (EW je km²)",
    "auslaenderanteil": "Bevölkerung am 31.12.2023 - Ausländer/-innen (%)",
}
BESCHRIFTUNG = {
    "SPD_2021": "SPD-Anteil 2021 (Kontrolle)",
    "alter_60plus": "Anteil 60 Jahre und älter",
    "einkommen": "Verfügbares Einkommen je EW",
    "arbeitslosigkeit": "Arbeitslosenquote",
    "hochschulreife": "Schulabgänger mit Hochschulreife",
    "produz_gewerbe": "Beschäftigte Produzierendes Gewerbe",
    "dichte_log": "Bevölkerungsdichte (log)",
    "auslaenderanteil": "Ausländeranteil",
    "region[T.Ost]": "Region Ost (statt West)",
    "region[T.Berlin]": "Region Berlin (statt West)",
}

PARTEIEN = [("CDU_CSU", "CDU/CSU"), ("AfD", "AfD"), ("GRUENE", "GRÜNE"),
            ("LINKE", "Die Linke"), ("FDP", "FDP"), ("FW", "FREIE WÄHLER"),
            ("Sonstige", "Sonstige")]

# Farben für die Regionen in den Streudiagrammen (Gruppen, keine Parteien)
REGION_FARBE = {"West": "#257de0", "Ost": "#f47230", "Berlin": "#00b894"}
TEXT, TEXT_HELL, GITTER = "#191919", "#666666", "#e7e7e7"


def pruefen(bedingung, meldung):
    if not bedingung:
        raise SystemExit(f"KONTROLLE FEHLGESCHLAGEN: {meldung}")
    print(f"  ok: {meldung}")


def zahl(x, stellen=2):
    """Zahl in deutscher Schreibweise ("–", wenn nicht berechenbar)."""
    if pd.isna(x):
        return "–"
    return f"{x:.{stellen}f}".replace("-", "−").replace(".", ",")


def markdown_tabelle(df):
    """Einfache Markdown-Tabelle ohne Zusatzpaket."""
    kopf = "| " + " | ".join(df.columns) + " |"
    linie = "|" + "|".join("---" for _ in df.columns) + "|"
    zeilen = ["| " + " | ".join(str(v) for v in zeile) + " |" for zeile in df.values]
    return "\n".join([kopf, linie, *zeilen])


# --- Daten zusammenführen --------------------------------------------------------
def lade_daten():
    wahl = pd.read_csv(DATEN / "zweitstimmen_wahlkreise.csv").set_index("wahlkreis_nr")
    struktur = pd.read_csv(DATEN / "strukturdaten.csv").set_index("Wahlkreis-Nr.")
    pruefen(set(wahl.index) == set(struktur.index), "299 gleiche Wahlkreisnummern")

    d = wahl.copy()
    d["land"] = struktur["Land"]
    d["region"] = np.where(d["land"] == "Berlin", "Berlin",
                           np.where(d["land"].isin(OST), "Ost", "West"))
    d["alter_60plus"] = (struktur["Alter von ... bis ... Jahren am 31.12.2023 - 60-74 (%)"]
                         + struktur["Alter von ... bis ... Jahren am 31.12.2023 - 75 und mehr (%)"])
    for kurz, spalte in MERKMALE.items():
        if spalte is not None:
            d[kurz] = struktur[spalte]
    # Die Dichte reicht von unter 50 bis über 10.000 EW je km². Der Logarithmus
    # macht aus "zehnmal so dicht" einen gleich großen Schritt.
    d["dichte_log"] = np.log(d["dichte_log"])
    d["cluster"] = cluster_aus_fussnoten(struktur)
    print(f"  Regionen: {d['region'].value_counts().to_dict()}")
    return d


def cluster_aus_fussnoten(struktur):
    """Gruppen von Wahlkreisen, die sich Strukturwerte teilen, aus den
    Fußnoten der Bundeswahlleiterin. Alle anderen Wahlkreise bilden je eine
    eigene Gruppe."""
    cluster = pd.Series([f"WK{n}" for n in struktur.index], index=struktur.index)
    fussnoten = struktur["Fußnoten"].dropna()
    # 1. "Die Stadt X bildet mehrere Wahlkreise ..." -> Gruppe X
    for nr, text in fussnoten.items():
        treffer = re.match(r"Die Stadt (.+?) bildet mehrere Wahlkreise", text)
        if treffer:
            cluster[nr] = treffer.group(1)
    # 2. "... gelten für den kompletten Kreis ... in den Wahlkreisen 41 bis 43
    #    und 47 ..." -> alle genannten Wahlkreise in eine Gruppe
    for nr, text in fussnoten.items():
        treffer = re.search(r"gelten für (?:den |die )?komplette[n]? (.+?), daher "
                            r"sind in den Wahlkreisen (.+?) die gleichen", text)
        if treffer:
            name, liste = treffer.groups()
            nummern = set()
            for teil in re.split(r",| und ", liste):
                bereich = [int(z) for z in re.findall(r"\d+", teil)]
                if len(bereich) == 2 and "bis" in teil:
                    nummern.update(range(bereich[0], bereich[1] + 1))
                else:
                    nummern.update(bereich)
            for n in nummern:
                cluster[n] = name
    return cluster


# --- Teil 1: Korrelationen und Streudiagramme ---------------------------------------
def korrelationen(d):
    print("Teil 1: Korrelationen")
    zeilen = []
    for kurz, name in PARTEIEN + [("BSW", "BSW")]:
        paare = [("Anteil 2025", "SPD_2025", f"{kurz}_2025")]
        if kurz == "BSW":
            # BSW hat keine Veränderung: Vergleich mit dem BSW-Anteil 2025
            paare.append(("SPD-Veränderung mit BSW-Anteil 2025", "SPD_diff", "BSW_2025"))
        else:
            paare.append(("Veränderung", "SPD_diff", f"{kurz}_diff"))
        for art, x, y in paare:
            zeile = {"Partei": name, "Vergleich": art}
            for gebiet, teil in (("alle", d), ("West", d[d.region == "West"]),
                                 ("Ost", d[d.region == "Ost"])):
                paar = teil[[x, y]].dropna()  # GRÜNE 2021 im Saarland fehlt
                zeile[f"r ({gebiet})"] = round(paar[x].corr(paar[y]), 2)
                zeile[f"n ({gebiet})"] = len(paar)
            zeilen.append(zeile)
    tabelle = pd.DataFrame(zeilen)
    tabelle.to_csv(TABELLEN / "korrelationen.csv", index=False)
    print(tabelle.to_string(index=False))
    return tabelle


def streudiagramme(d, x, paare, titel, x_text, datei):
    fig, achsen = plt.subplots(2, 4, figsize=(13, 7.2), sharex=True)
    fig.subplots_adjust(left=0.06, right=0.99, top=0.86, bottom=0.14,
                        wspace=0.28, hspace=0.32)
    for ax, (y, name) in zip(achsen.flat, paare):
        for region, farbe in REGION_FARBE.items():
            teil = d[d.region == region]
            ax.scatter(teil[x], teil[y], s=10, color=farbe, alpha=0.75,
                       linewidths=0.3, edgecolors="white", label=region)
        paar = d[[x, y]].dropna()
        r = paar[x].corr(paar[y])
        ax.set_title(f"{name}   r = {zahl(r)}", fontsize=9.5, color=TEXT, loc="left")
        ax.grid(color=GITTER, linewidth=0.6)
        ax.set_axisbelow(True)
        for seite in ("top", "right"):
            ax.spines[seite].set_visible(False)
        ax.tick_params(labelsize=8, colors=TEXT_HELL)
    for ax in achsen[1]:
        ax.set_xlabel(x_text, fontsize=8.5, color=TEXT_HELL)
    achsen[0, 0].legend(title="Region", fontsize=8, title_fontsize=8,
                        frameon=False, loc="best")
    fig.suptitle(titel, x=0.06, y=0.97, ha="left", fontsize=12.5, color=TEXT)
    fig.text(0.06, 0.915, "Jeder Punkt ist ein Wahlkreis. r = Korrelation über alle "
             "Wahlkreise. Zusammenhänge zwischen Gebieten, keine Wählerwanderungen.",
             fontsize=8.5, color=TEXT_HELL)
    fig.text(0.06, 0.01, QUELLE, fontsize=6.5, color=TEXT_HELL)
    fig.savefig(BILDER / datei, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"  gespeichert: output/figures/{datei}")


# --- Teil 2: Regressionsmodell -------------------------------------------------------
def modell(d):
    print("Teil 2: Regressionsmodell")
    erklaerend = ["SPD_2021", *MERKMALE]
    pruefen(d[erklaerend + ["SPD_diff"]].notna().all().all(),
            "keine fehlenden Werte in den Modellvariablen")

    # Standardisieren: Mittelwert 0, Standardabweichung 1
    z = d.copy()
    for v in erklaerend:
        z[v] = (d[v] - d[v].mean()) / d[v].std()

    formel = ("SPD_diff ~ " + " + ".join(erklaerend)
              + " + C(region, Treatment(reference='West'))")
    # Namen der Regionen-Koeffizienten vereinfachen
    z["region"] = pd.Categorical(z["region"], categories=["West", "Ost", "Berlin"])
    formel = formel.replace("C(region, Treatment(reference='West'))", "region")

    # Hauptmodell: alle 299 Wahlkreise, geclusterte Standardfehler
    gruppen = pd.factorize(z["cluster"])[0]
    haupt = smf.ols(formel, data=z).fit(cov_type="cluster",
                                        cov_kwds={"groups": gruppen})
    geteilt = z["cluster"].map(z["cluster"].value_counts()) > 1
    print(f"  Cluster: {z['cluster'].nunique()} Gruppen, "
          f"{geteilt.sum()} Wahlkreise teilen sich Strukturwerte")

    # Kontrolllauf: ohne die Wahlkreise mit geteilten Strukturwerten.
    # Dort gibt es keine Cluster mehr, daher robuste Standardfehler (HC3).
    # Alle 12 Berliner Wahlkreise teilen sich Stadtwerte und fallen hier weg.
    # Die Region "Berlin" muss dann aus den Kategorien entfernt werden, sonst
    # entsteht eine leere Spalte und das Modell ist nicht eindeutig lösbar.
    z_ohne = z[~geteilt].copy()
    z_ohne["region"] = z_ohne["region"].cat.remove_unused_categories()
    ohne = smf.ols(formel, data=z_ohne).fit(cov_type="HC3")
    pruefen(ohne.model.exog.shape[1] == np.linalg.matrix_rank(ohne.model.exog),
            "Kontrolllauf eindeutig lösbar (keine leeren oder doppelten Spalten)")

    # Prüfung auf zu starke Überschneidung der Merkmale (VIF)
    X = haupt.model.exog
    vif = pd.Series([variance_inflation_factor(X, i) for i in range(1, X.shape[1])],
                    index=haupt.model.exog_names[1:])
    print("  VIF (Werte über 5 gelten als bedenklich):")
    print(vif.round(2).to_string())

    ergebnis = pd.DataFrame({
        "Merkmal": [BESCHRIFTUNG.get(n, n) for n in haupt.params.index],
        "Koeffizient": haupt.params.values,
        "KI_unten": haupt.conf_int()[0].values,
        "KI_oben": haupt.conf_int()[1].values,
        "p_Wert": haupt.pvalues.values,
        "Koeffizient_ohne_geteilte": ohne.params.reindex(haupt.params.index).values,
        "p_Wert_ohne_geteilte": ohne.pvalues.reindex(haupt.params.index).values,
        "VIF": vif.reindex(haupt.params.index).values,
    }, index=haupt.params.index)
    ergebnis.round(4).to_csv(TABELLEN / "modell_koeffizienten.csv", index=False)
    print(f"  R² Hauptmodell: {haupt.rsquared:.3f} (n = {int(haupt.nobs)}), "
          f"Kontrolllauf: {ohne.rsquared:.3f} (n = {int(ohne.nobs)})")
    schreibe_markdown(ergebnis, haupt, ohne)
    koeffizientendiagramm(ergebnis.drop(index="Intercept"), haupt, ohne)
    return ergebnis


def schreibe_markdown(ergebnis, haupt, ohne):
    t = ergebnis.drop(index="Intercept")
    anzeige = pd.DataFrame({
        "Merkmal": t["Merkmal"],
        "Koeffizient": [zahl(v) for v in t["Koeffizient"]],
        "95-%-Intervall": [f"{zahl(a)} bis {zahl(b)}" for a, b in zip(t.KI_unten, t.KI_oben)],
        "p-Wert": [zahl(v, 3) for v in t["p_Wert"]],
        "ohne geteilte WK": [zahl(v) for v in t["Koeffizient_ohne_geteilte"]],
        "VIF": [zahl(v, 1) for v in t["VIF"]],
    })
    text = f"""# Regressionsmodell: SPD-Veränderung 2021 → 2025

Erklärt wird die Veränderung des SPD-Zweitstimmenanteils in Prozentpunkten.
Alle Merkmale außer der Region sind standardisiert. Ein Koeffizient gibt an, um
wie viele Prozentpunkte die Veränderung im Schnitt anders ausfällt, wenn das
Merkmal um eine Standardabweichung höher ist und alle anderen Merkmale gleich
sind. Negative Werte bedeuten einen größeren Verlust.

Die Region ist im Vergleich zu West angegeben. Standardfehler geclustert nach
Wahlkreisen mit gemeinsamen Strukturwerten (Städte und Kreise laut Fußnoten der
Bundeswahlleiterin).

- Hauptmodell: n = {int(haupt.nobs)}, R² = {zahl(haupt.rsquared, 3)}
- Kontrolllauf ohne Wahlkreise mit geteilten Strukturwerten: n = {int(ohne.nobs)}, R² = {zahl(ohne.rsquared, 3)}
  (alle Berliner Wahlkreise fallen dabei weg, daher dort kein Wert für Berlin)

{markdown_tabelle(anzeige)}

Die Ergebnisse beschreiben Gebiete, nicht Personen. Sie zeigen Zusammenhänge,
keine Ursachen.
"""
    (TABELLEN / "modell_ergebnis.md").write_text(text, encoding="utf-8")
    print("  gespeichert: output/tabellen/modell_ergebnis.md")


def koeffizientendiagramm(t, haupt, ohne):
    fig, ax = plt.subplots(figsize=(9, 6))
    fig.subplots_adjust(left=0.33, right=0.97, top=0.84, bottom=0.24)
    y = np.arange(len(t))[::-1]
    ax.axvline(0, color="#c2c2c2", linewidth=1)
    ax.hlines(y + 0.12, t.KI_unten, t.KI_oben, color="#257de0", linewidth=2)
    ax.plot(t.Koeffizient, y + 0.12, "o", color="#257de0", markersize=6,
            label=f"alle Wahlkreise (n = {int(haupt.nobs)}), 95-%-Intervall")
    ax.plot(t.Koeffizient_ohne_geteilte, y - 0.12, "D", color="#f47230",
            markersize=5, label=f"ohne Wahlkreise mit geteilten Strukturwerten "
                                f"(n = {int(ohne.nobs)})")
    ax.set_yticks(y)
    ax.set_yticklabels(t.Merkmal, fontsize=9, color=TEXT)
    ax.set_xlabel("Unterschied in der SPD-Veränderung in Prozentpunkten "
                  "(je Standardabweichung)", fontsize=9, color=TEXT_HELL)
    ax.grid(axis="x", color=GITTER, linewidth=0.6)
    ax.set_axisbelow(True)
    for seite in ("top", "right", "left"):
        ax.spines[seite].set_visible(False)
    ax.tick_params(axis="x", labelsize=8, colors=TEXT_HELL)
    ax.tick_params(axis="y", length=0)
    ax.legend(fontsize=8, frameon=False, loc="upper center",
              bbox_to_anchor=(0.4, -0.1), ncol=1)
    fig.suptitle("Strukturmerkmale und SPD-Veränderung 2021 → 2025",
                 x=0.02, y=0.96, ha="left", fontsize=12.5, color=TEXT)
    fig.text(0.02, 0.875, "Lineare Regression. Links von 0 = größerer Verlust. Region: "
             "Unterschied zu West in Prozentpunkten.\nZusammenhänge zwischen Gebieten, "
             "keine Ursachen.",
             fontsize=8.5, color=TEXT_HELL)
    fig.text(0.02, 0.01, QUELLE, fontsize=6.5, color=TEXT_HELL)
    fig.savefig(BILDER / "modell_koeffizienten.png", dpi=300, facecolor="white")
    plt.close(fig)
    print("  gespeichert: output/figures/modell_koeffizienten.png")


def main():
    TABELLEN.mkdir(parents=True, exist_ok=True)
    BILDER.mkdir(parents=True, exist_ok=True)
    d = lade_daten()
    pruefen(len(d) == 299, "299 Wahlkreise")

    korrelationen(d)
    streudiagramme(
        d, "SPD_2025", [(f"{k}_2025", n) for k, n in PARTEIEN] + [("BSW_2025", "BSW")],
        "SPD-Anteil 2025 und Anteile der anderen Parteien 2025 je Wahlkreis",
        "SPD-Anteil 2025 (%)", "streudiagramme_anteile_2025.png")
    streudiagramme(
        d, "SPD_diff", [(f"{k}_diff", n) for k, n in PARTEIEN]
        + [("BSW_2025", "BSW (Anteil 2025)")],
        "SPD-Veränderung und Veränderung der anderen Parteien 2021 → 2025 je Wahlkreis",
        "SPD-Veränderung (Prozentpunkte)", "streudiagramme_veraenderung.png")

    modell(d)


if __name__ == "__main__":
    main()
