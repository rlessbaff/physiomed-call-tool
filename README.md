# PHYSIOMED Call Tool – Prototyp

## Start

1. Python installieren.
2. In diesem Ordner ein Terminal öffnen.
3. Abhängigkeiten installieren:

   pip install -r requirements.txt

4. App starten:

   streamlit run app.py

Die App liest `Produkt_Masterfile.xlsx` direkt ein.

## Konzept

- **Call & Bedarf:** Einstiegsfragen aus dem Excel-Blatt `Einstiegsfragen`
- **Produktauswahl:** Filter aus dem `Masterfile`
- **Produktgespräch:** Optionen/Zubehör werden aktiv besprochen
- **Spickzettel:** Allgemein, Technische Daten und USP sind reine Information
- **Abschluss:** offene Punkte, nächster Schritt und automatisch erzeugte Zusammenfassung

## Prototyp-Hinweis

Dieser Stand speichert Calls noch nicht dauerhaft in einer Datenbank. Das ist bewusst der nächste Ausbauschritt, nachdem die Gesprächslogik im Team getestet wurde.
