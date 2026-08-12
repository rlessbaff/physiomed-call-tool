
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

st.set_page_config(page_title="PHYSIOMED Call Tool", page_icon="📋", layout="wide")

DEFAULT_FILE = Path(__file__).parent / "Produkt_Masterfile.xlsx"

@st.cache_data
def load_data(path):
    master = pd.read_excel(path, sheet_name="Masterfile", header=0)
    master = master.iloc[:, 1:] if str(master.columns[0]).startswith("Unnamed") else master
    master.columns = [str(c).strip() for c in master.columns]
    master = master.dropna(how="all")
    for c in ["Bereich","Med","Marke","Typ","Artikelnummer","Produkt","Gruppe","Thema","Beschreibung","Nachrüstbar","Weitere Details"]:
        if c in master.columns:
            master[c] = master[c].fillna("").astype(str).str.strip()

    raw = pd.read_excel(path, sheet_name="Einstiegsfragen", header=None)
    questions = []
    for r in [7,9,11,13,15,17,21,23,25]:  # Excel row numbers
        v = raw.iloc[r-1, 1] if len(raw) >= r else None
        if pd.notna(v) and str(v).strip():
            questions.append(str(v).strip())
    closing = []
    for r in [73,74,75]:
        v = raw.iloc[r-1, 1] if len(raw) >= r else None
        if pd.notna(v) and str(v).strip():
            closing.append(str(v).strip())
    return master, questions, closing

def uniq(series):
    return sorted([x for x in series.dropna().astype(str).str.strip().unique() if x])

def status_input(key, label):
    return st.radio(label, ["—", "Relevant", "Nicht relevant", "Abklären"], horizontal=True, key=key)

st.title("PHYSIOMED GROUP · Call Tool")
st.caption("Prototyp · geführter Gesprächsfragebogen mit Produkt-Spickzettel")

if not DEFAULT_FILE.exists():
    st.error("Produkt_Masterfile.xlsx wurde nicht gefunden.")
    st.stop()

df, entry_questions, closing_questions = load_data(DEFAULT_FILE)

tabs = st.tabs(["1 · Call & Bedarf", "2 · Produktauswahl", "3 · Produktgespräch", "4 · Abschluss"])

with tabs[0]:
    st.subheader("Call")
    c1,c2,c3,c4 = st.columns(4)
    customer = c1.text_input("Name Kunde", key="customer")
    institution = c2.text_input("Institution", key="institution")
    email = c3.text_input("E-Mail", key="email")
    phone = c4.text_input("Tel-Nr.", key="phone")
    c5,c6 = st.columns(2)
    seller = c5.text_input("Verkäufer/in", key="seller")
    call_date = c6.date_input("Datum", value=date.today(), key="call_date")

    st.subheader("Einstiegsfragen")
    for i, q in enumerate(entry_questions):
        st.text_area(q, height=75, key=f"entry_{i}")

with tabs[1]:
    st.subheader("Produkt auswählen")
    c1,c2,c3,c4 = st.columns(4)

    areas = uniq(df["Bereich"])
    area = c1.selectbox("Bereich", ["Alle"] + areas, key="area")
    f = df if area == "Alle" else df[df["Bereich"] == area]

    med_opts = uniq(f["Med"])
    med = c2.selectbox("Medizinprodukt", ["Alle"] + med_opts, key="med")
    if med != "Alle":
        f = f[f["Med"] == med]

    brands = uniq(f["Marke"])
    brand = c3.selectbox("Marke / Linie", ["Alle"] + brands, key="brand")
    if brand != "Alle":
        f = f[f["Marke"] == brand]

    products = uniq(f["Produkt"])
    product = c4.selectbox("Produkt", ["Bitte wählen"] + products, key="product")

    if product != "Bitte wählen":
        p = df[df["Produkt"] == product]
        st.success(f"Ausgewählt: {product}")
        meta = p.iloc[0]
        st.caption(f"Bereich: {meta.get('Bereich','')} · Marke/Linie: {meta.get('Marke','')} · Med: {meta.get('Med','') or '—'}")

with tabs[2]:
    product = st.session_state.get("product", "Bitte wählen")
    if product == "Bitte wählen":
        st.info("Bitte zuerst im Tab „Produktauswahl“ ein Gerät auswählen.")
    else:
        p = df[df["Produkt"] == product].copy()
        st.subheader(product)

        left, right = st.columns([1.15, 0.85], gap="large")

        with left:
            st.markdown("### Gespräch")
            st.caption("Nur Punkte ausfüllen, die im Call relevant sind.")

            st.markdown("#### Anforderungen / offene Punkte")
            st.text_area("Was ist für den Kunden bei diesem Gerät besonders wichtig?", height=100, key=f"need_{product}")

            optional = p[p["Gruppe"].str.lower().isin(["optional","zubehör","zubehor"])]
            if len(optional):
                st.markdown("#### Optionen & Zubehör")
                for idx, row in optional.iterrows():
                    title = row["Thema"] or "Option"
                    desc = row["Beschreibung"]
                    with st.container(border=True):
                        st.markdown(f"**{title}**")
                        if desc:
                            st.caption(desc)
                        status_input(f"opt_{idx}", "Kundenrelevanz")
                        st.text_input("Notiz", key=f"opt_note_{idx}")

            st.markdown("#### Eigene Gesprächsnotizen")
            st.text_area("Notizen", height=150, key=f"notes_{product}")

        with right:
            st.markdown("### 📌 Spickzettel")
            st.caption("Nur zur Information – hier muss nichts ausgefüllt werden.")

            for group in ["Allgemein", "Techn. Daten", "USP"]:
                g = p[p["Gruppe"].str.lower() == group.lower()]
                if len(g):
                    with st.expander(group, expanded=(group != "Techn. Daten")):
                        for _, row in g.iterrows():
                            topic = row["Thema"] or "Info"
                            desc = row["Beschreibung"]
                            if desc:
                                st.markdown(f"**{topic}:** {desc}")
                            else:
                                st.markdown(f"**{topic}**")

            other = p[~p["Gruppe"].str.lower().isin(["allgemein","techn. daten","optional","usp","zubehör","zubehor"])]
            if len(other):
                with st.expander("Weitere Informationen"):
                    for _, row in other.iterrows():
                        st.markdown(f"**{row['Gruppe']} · {row['Thema']}:** {row['Beschreibung']}")

with tabs[3]:
    st.subheader("Call abschliessen")
    for i, q in enumerate(closing_questions):
        st.text_area(q, height=70, key=f"closing_{i}")

    c1,c2 = st.columns(2)
    favorite = c1.text_input("Favorisiertes Gerät / Lösung", value="" if st.session_state.get("product")=="Bitte wählen" else st.session_state.get("product",""), key="favorite")
    next_step = c2.selectbox("Nächster Schritt", ["", "Angebot erstellen", "Demo / Vorführung", "Technisch abklären", "Follow-up", "Kein weiterer Schritt"], key="next_step")
    open_points = st.text_area("Offene Punkte", height=100, key="open_points")
    followup = st.text_input("Follow-up / Termin", key="followup")

    if st.button("Zusammenfassung erstellen", type="primary"):
        lines = []
        lines.append(f"Kunde: {st.session_state.get('customer','')}")
        lines.append(f"Institution: {st.session_state.get('institution','')}")
        lines.append(f"Datum: {st.session_state.get('call_date','')}")
        lines.append(f"Verkäufer/in: {st.session_state.get('seller','')}")
        lines.append(f"Produkt: {st.session_state.get('product','')}")
        lines.append("")
        lines.append("BEDARF")
        for i,q in enumerate(entry_questions):
            a = st.session_state.get(f"entry_{i}","").strip()
            if a: lines.append(f"- {q}\n  {a}")
        prod = st.session_state.get("product","")
        if prod and prod != "Bitte wählen":
            lines.append("")
            lines.append("PRODUKTGESPRÄCH")
            n = st.session_state.get(f"need_{prod}","").strip()
            if n: lines.append(f"- Anforderungen: {n}")
            p = df[df["Produkt"] == prod]
            optional = p[p["Gruppe"].str.lower().isin(["optional","zubehör","zubehor"])]
            selected = []
            for idx,row in optional.iterrows():
                status = st.session_state.get(f"opt_{idx}","—")
                note = st.session_state.get(f"opt_note_{idx}","").strip()
                if status != "—" or note:
                    selected.append(f"- {row['Thema']}: {status}" + (f" · {note}" if note else ""))
            if selected:
                lines.append("Optionen/Zubehör:")
                lines.extend(selected)
            notes = st.session_state.get(f"notes_{prod}","").strip()
            if notes: lines.append(f"- Notizen: {notes}")
        lines.append("")
        lines.append("ABSCHLUSS")
        lines.append(f"- Favorit: {st.session_state.get('favorite','')}")
        lines.append(f"- Nächster Schritt: {st.session_state.get('next_step','')}")
        if st.session_state.get("open_points",""): lines.append(f"- Offene Punkte: {st.session_state['open_points']}")
        if st.session_state.get("followup",""): lines.append(f"- Follow-up: {st.session_state['followup']}")
        summary = "\n".join(lines)
        st.text_area("Call-Zusammenfassung", summary, height=420)
        st.download_button("Zusammenfassung als TXT", summary, file_name="call_zusammenfassung.txt", mime="text/plain")

st.divider()
st.caption(f"Datenbasis: Produkt_Masterfile.xlsx · {df['Produkt'].nunique()} Produkte · {len(df)} Produktdatenpunkte")
