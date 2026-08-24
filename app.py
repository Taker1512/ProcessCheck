"""ProcessCheck – Eingabeformular fuer die Ersteinschaetzung von Geschaeftsprozessen."""

import streamlit as st

from example_data import BEISPIEL_PROZESS

HAEUFIGKEITEN = ["taeglich", "woechentlich", "monatlich", "selten"]

st.set_page_config(page_title="ProcessCheck", page_icon="✅")

st.title("ProcessCheck")
st.write(
    "Erfasse einen Geschaeftsprozess, um spaeter dessen Automatisierungspotenzial "
    "einzuschaetzen."
)

if st.button("Beispielprozess laden"):
    st.session_state["name"] = BEISPIEL_PROZESS["name"]
    st.session_state["beschreibung"] = BEISPIEL_PROZESS["beschreibung"]
    st.session_state["haeufigkeit"] = BEISPIEL_PROZESS["haeufigkeit"]
    st.session_state["dauer_minuten"] = BEISPIEL_PROZESS["dauer_minuten"]
    st.session_state["manueller_anteil_prozent"] = BEISPIEL_PROZESS[
        "manueller_anteil_prozent"
    ]
    st.session_state["wiederkehrend"] = "Ja" if BEISPIEL_PROZESS["wiederkehrend"] else "Nein"

name = st.text_input("Prozessname", key="name")
beschreibung = st.text_area("Prozessbeschreibung", key="beschreibung")
haeufigkeit = st.selectbox("Haeufigkeit", HAEUFIGKEITEN, key="haeufigkeit")
dauer_minuten = st.number_input(
    "Dauer pro Durchlauf (Minuten)", min_value=0, step=5, key="dauer_minuten"
)
manueller_anteil_prozent = st.slider(
    "Manueller Anteil (%)", min_value=0, max_value=100, key="manueller_anteil_prozent"
)
wiederkehrend = st.radio("Wiederkehrender Prozess?", ["Ja", "Nein"], key="wiederkehrend")

st.divider()
st.subheader("Erfasste Eingaben")
st.write(
    {
        "Prozessname": name,
        "Beschreibung": beschreibung,
        "Haeufigkeit": haeufigkeit,
        "Dauer pro Durchlauf (Minuten)": dauer_minuten,
        "Manueller Anteil (%)": manueller_anteil_prozent,
        "Wiederkehrend": wiederkehrend,
    }
)
