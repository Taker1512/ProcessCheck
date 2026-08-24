"""ProcessCheck – Eingabeformular und Score-Berechnung für Geschäftsprozesse."""

import streamlit as st

from example_data import BEISPIEL_PROZESS
from scoring import (
    berechne_score_aufschluesselung,
    erkenne_engpaesse,
    erstelle_dateinamen,
    erstelle_markdown_bericht,
    erstelle_verbesserungsvorschlaege,
    formatiere_dezimalzahl,
    formatiere_haeufigkeit,
    score_einordnung,
)

HAEUFIGKEITEN = ["taeglich", "woechentlich", "monatlich", "selten"]

st.set_page_config(page_title="ProcessCheck", page_icon="✅", layout="centered")

st.title("ProcessCheck")
st.write(
    "Erfasse einen Geschäftsprozess, um sein Automatisierungspotenzial "
    "einzuschätzen."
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
haeufigkeit = st.selectbox(
    "Häufigkeit", HAEUFIGKEITEN, key="haeufigkeit", format_func=formatiere_haeufigkeit
)
dauer_minuten = st.number_input(
    "Dauer pro Durchlauf (Minuten)", min_value=0, step=5, key="dauer_minuten"
)
manueller_anteil_prozent = st.slider(
    "Manueller Anteil (%)", min_value=0, max_value=100, key="manueller_anteil_prozent"
)
wiederkehrend = st.radio(
    "Ist der Ablauf wiederkehrend und weitgehend regelbasiert?",
    ["Ja", "Nein"],
    key="wiederkehrend",
)

st.divider()

if st.button("Automatisierungspotenzial auswerten"):
    st.session_state["ausgewertet"] = True

if st.session_state.get("ausgewertet"):
    try:
        aufschluesselung = berechne_score_aufschluesselung(
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=(wiederkehrend == "Ja"),
        )
    except ValueError as fehler:
        st.error(f"Eingabe ungültig: {fehler}")
    else:
        score = int(aufschluesselung["gesamtscore"])

        st.subheader("Ergebnis")
        st.metric("Automatisierungs-Score", f"{score} / 100")
        st.progress(score / 100)
        st.write(f"**Einordnung:** {score_einordnung(score)}")

        st.write(
            f"Jährlicher Gesamtaufwand: "
            f"**{formatiere_dezimalzahl(aufschluesselung['jahresaufwand_stunden'])} "
            "Stunden**"
        )
        st.write(
            f"Davon jährlicher manueller Aufwand: "
            f"**{formatiere_dezimalzahl(aufschluesselung['manueller_jahresaufwand_stunden'])} "
            "Stunden**"
        )

        st.subheader("Wie der Score zustande kommt")
        st.write(
            f"- Aufwandsteilwert (manueller Jahresaufwand, gedeckelt bei 100): "
            f"**{formatiere_dezimalzahl(aufschluesselung['aufwand_teilwert'])}** "
            f"von 100 Punkten, gewichtet mit 50 %"
        )
        st.write(
            f"- Manueller Anteil: **{aufschluesselung['manueller_anteil_teilwert']:.0f}** "
            f"von 100 Punkten, gewichtet mit 30 %"
        )
        st.write(
            f"- Wiederholbarkeitsteilwert: "
            f"**{aufschluesselung['wiederholbarkeit_teilwert']:.0f}** von 100 Punkten, "
            f"gewichtet mit 20 %"
        )

        engpaesse = erkenne_engpaesse(
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=(wiederkehrend == "Ja"),
            manueller_jahresaufwand_stunden=aufschluesselung[
                "manueller_jahresaufwand_stunden"
            ],
        )

        st.subheader("Erkannte Engpässe")
        if engpaesse:
            for engpass in engpaesse:
                st.write(f"- **{engpass['titel']}:** {engpass['begruendung']}")
        else:
            st.write("Es wurden keine besonderen Engpässe erkannt.")

        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung=beschreibung,
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=(wiederkehrend == "Ja"),
            manueller_jahresaufwand_stunden=aufschluesselung[
                "manueller_jahresaufwand_stunden"
            ],
        )

        st.subheader("Empfohlene nächste Schritte")
        for vorschlag in vorschlaege:
            st.markdown(f"**{vorschlag['kategorie']}: {vorschlag['titel']}**")
            st.write(f"Begründung: {vorschlag['begruendung']}")
            st.write(f"Nächster Schritt: {vorschlag['naechster_schritt']}")
            st.divider()
        st.caption(
            "Die Vorschläge werden regelbasiert aus den Eingaben abgeleitet und "
            "ersetzen keine individuelle Beratung."
        )

        st.info(
            "Diese Auswertung ist eine regelbasierte Ersteinschätzung und ersetzt "
            "keine vollständige Wirtschaftlichkeitsanalyse."
        )

        bericht = erstelle_markdown_bericht(
            name=name,
            beschreibung=beschreibung,
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=(wiederkehrend == "Ja"),
            aufschluesselung=aufschluesselung,
            engpaesse=engpaesse,
            vorschlaege=vorschlaege,
        )
        st.download_button(
            "Auswertung als Markdown herunterladen",
            data=bericht.encode("utf-8"),
            file_name=erstelle_dateinamen(name),
            mime="text/markdown",
        )
