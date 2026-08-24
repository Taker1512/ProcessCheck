"""ProcessCheck – regelbasierte Berechnung des Automatisierungs-Scores."""

import re

AUSFUEHRUNGEN_PRO_JAHR: dict[str, int] = {
    "taeglich": 250,
    "woechentlich": 52,
    "monatlich": 12,
    "selten": 4,
}


def pruefe_eingaben(
    haeufigkeit: str,
    dauer_minuten: float,
    manueller_anteil_prozent: float,
) -> None:
    """Prüft die Eingaben und wirft ValueError mit verständlicher Meldung."""
    if haeufigkeit not in AUSFUEHRUNGEN_PRO_JAHR:
        gueltige = ", ".join(AUSFUEHRUNGEN_PRO_JAHR)
        raise ValueError(f"Ungültige Häufigkeit '{haeufigkeit}'. Gültig sind: {gueltige}.")
    if dauer_minuten < 0:
        raise ValueError("Die Dauer pro Durchlauf darf nicht negativ sein.")
    if not 0 <= manueller_anteil_prozent <= 100:
        raise ValueError("Der manuelle Anteil muss zwischen 0 und 100 Prozent liegen.")


def berechne_jahresaufwand_stunden(haeufigkeit: str, dauer_minuten: float) -> float:
    """Jährlicher Gesamtaufwand in Stunden = Ausführungen pro Jahr x Dauer / 60."""
    ausfuehrungen = AUSFUEHRUNGEN_PRO_JAHR[haeufigkeit]
    return ausfuehrungen * dauer_minuten / 60


def berechne_manuellen_jahresaufwand_stunden(
    jahresaufwand_stunden: float, manueller_anteil_prozent: float
) -> float:
    """Jährlicher manueller Aufwand = Gesamtaufwand x manueller Anteil / 100."""
    return jahresaufwand_stunden * manueller_anteil_prozent / 100


def berechne_score_aufschluesselung(
    haeufigkeit: str,
    dauer_minuten: float,
    manueller_anteil_prozent: float,
    wiederkehrend: bool,
) -> dict[str, float]:
    """Berechnet alle Teilwerte und den Gesamtscore nachvollziehbar."""
    pruefe_eingaben(haeufigkeit, dauer_minuten, manueller_anteil_prozent)

    jahresaufwand_stunden = berechne_jahresaufwand_stunden(haeufigkeit, dauer_minuten)
    manueller_jahresaufwand_stunden = berechne_manuellen_jahresaufwand_stunden(
        jahresaufwand_stunden, manueller_anteil_prozent
    )

    aufwand_teilwert = min(manueller_jahresaufwand_stunden, 100)
    wiederholbarkeit_teilwert = 100 if wiederkehrend else 0

    gesamtscore = (
        0.5 * aufwand_teilwert
        + 0.3 * manueller_anteil_prozent
        + 0.2 * wiederholbarkeit_teilwert
    )
    gesamtscore = round(gesamtscore)
    gesamtscore = max(0, min(100, gesamtscore))

    return {
        "jahresaufwand_stunden": jahresaufwand_stunden,
        "manueller_jahresaufwand_stunden": manueller_jahresaufwand_stunden,
        "aufwand_teilwert": aufwand_teilwert,
        "manueller_anteil_teilwert": manueller_anteil_prozent,
        "wiederholbarkeit_teilwert": wiederholbarkeit_teilwert,
        "gesamtscore": gesamtscore,
    }


def berechne_score(
    haeufigkeit: str,
    dauer_minuten: float,
    manueller_anteil_prozent: float,
    wiederkehrend: bool,
) -> int:
    """Gibt nur den Gesamtscore (0-100) zurück."""
    aufschluesselung = berechne_score_aufschluesselung(
        haeufigkeit, dauer_minuten, manueller_anteil_prozent, wiederkehrend
    )
    return int(aufschluesselung["gesamtscore"])


def score_einordnung(score: int) -> str:
    """Ordnet den Score in eine verständliche Kategorie ein."""
    if score < 40:
        return "geringes Automatisierungspotenzial"
    if score < 70:
        return "mittleres Automatisierungspotenzial"
    return "hohes Automatisierungspotenzial"


# --- Engpassanalyse ---------------------------------------------------

HAEUFIGE_HAEUFIGKEITEN = ("taeglich", "woechentlich")

HAEUFIGKEIT_ANZEIGE: dict[str, str] = {
    "taeglich": "täglich",
    "woechentlich": "wöchentlich",
    "monatlich": "monatlich",
    "selten": "selten",
}


def formatiere_dezimalzahl(wert: float) -> str:
    """Formatiert eine Zahl mit maximal einer Nachkommastelle und Komma (de).

    Ganzzahlige Werte werden ohne Nachkommastelle dargestellt (z. B. 15,0 -> 15).
    """
    gerundet = round(wert, 1)
    if gerundet == int(gerundet):
        return str(int(gerundet))
    return f"{gerundet:.1f}".replace(".", ",")


def formatiere_haeufigkeit(haeufigkeit: str) -> str:
    """Bildet einen internen Haeufigkeitswert auf die deutsche Anzeige ab."""
    return HAEUFIGKEIT_ANZEIGE.get(haeufigkeit, haeufigkeit)


def erkenne_engpaesse(
    haeufigkeit: str,
    dauer_minuten: float,
    manueller_anteil_prozent: float,
    wiederkehrend: bool,
    manueller_jahresaufwand_stunden: float,
) -> list[dict[str, str]]:
    """Erkennt regelbasiert mögliche Engpässe anhand fester Schwellenwerte."""
    engpaesse: list[dict[str, str]] = []

    if manueller_anteil_prozent >= 70:
        engpaesse.append(
            {
                "titel": "Hoher manueller Anteil",
                "begruendung": (
                    f"{manueller_anteil_prozent:.0f} % des Prozesses werden manuell "
                    "durchgeführt."
                ),
            }
        )

    if manueller_jahresaufwand_stunden >= 50:
        engpaesse.append(
            {
                "titel": "Hoher jährlicher Zeitaufwand",
                "begruendung": (
                    f"Der manuelle Aufwand beträgt rund "
                    f"{formatiere_dezimalzahl(manueller_jahresaufwand_stunden)} "
                    "Stunden pro Jahr."
                ),
            }
        )

    if haeufigkeit in HAEUFIGE_HAEUFIGKEITEN:
        engpaesse.append(
            {
                "titel": "Hohe Wiederholungsfrequenz",
                "begruendung": (
                    f"Der Prozess wird {formatiere_haeufigkeit(haeufigkeit)} "
                    "durchgeführt."
                ),
            }
        )

    if dauer_minuten >= 30:
        engpaesse.append(
            {
                "titel": "Lange Bearbeitungsdauer",
                "begruendung": (
                    f"Ein Durchlauf dauert etwa {dauer_minuten:.0f} Minuten."
                ),
            }
        )

    if not wiederkehrend:
        engpaesse.append(
            {
                "titel": "Geringe Standardisierung",
                "begruendung": (
                    "Der Ablauf ist nicht als wiederkehrend und weitgehend "
                    "regelbasiert markiert."
                ),
            }
        )

    return engpaesse


# --- Verbesserungsvorschläge ------------------------------------------

INTEGRATIONS_BEGRIFFE = (
    "übertrag",
    "einpfleg",
    "eingepflegt",
    "kopier",
    "abgleich",
    "abgeglichen",
)
DOKUMENT_BEGRIFFE = ("rechnung", "dokument", "pdf", "anhang", "e-mail", "email")


def _enthaelt_begriff(beschreibung: str, begriffe: tuple[str, ...]) -> bool:
    text = beschreibung.lower()
    return any(begriff in text for begriff in begriffe)


def erstelle_verbesserungsvorschlaege(
    beschreibung: str,
    haeufigkeit: str,
    dauer_minuten: float,
    manueller_anteil_prozent: float,
    wiederkehrend: bool,
    manueller_jahresaufwand_stunden: float,
) -> list[dict[str, str]]:
    """Erstellt regelbasierte, priorisierte Verbesserungsvorschläge (2 bis 4)."""
    vorschlaege: list[dict[str, str]] = []

    if not wiederkehrend:
        vorschlaege.append(
            {
                "kategorie": "Prozessoptimierung",
                "titel": "Prozessschritte dokumentieren und vereinheitlichen",
                "begruendung": (
                    "Der Ablauf ist noch nicht durchgängig wiederkehrend und "
                    "regelbasiert, daher ist eine Standardisierung die Grundlage "
                    "für weitere Maßnahmen."
                ),
                "naechster_schritt": (
                    "Prozessschritte in einer klaren Checkliste oder "
                    "Arbeitsanweisung festhalten."
                ),
            }
        )

    if wiederkehrend and haeufigkeit in HAEUFIGE_HAEUFIGKEITEN:
        vorschlaege.append(
            {
                "kategorie": "Klassische Automatisierung",
                "titel": "Workflow-Automatisierung prüfen",
                "begruendung": (
                    f"Der Prozess läuft {formatiere_haeufigkeit(haeufigkeit)} und "
                    "weitgehend regelbasiert ab, was sich für automatische "
                    "Weiterleitung, Benachrichtigungen oder eine Low-Code-Lösung "
                    "eignet."
                ),
                "naechster_schritt": (
                    "Wiederkehrende Teilschritte identifizieren und mit einer "
                    "Workflow- oder Low-Code-Lösung automatisieren."
                ),
            }
        )

    if _enthaelt_begriff(beschreibung, INTEGRATIONS_BEGRIFFE):
        vorschlaege.append(
            {
                "kategorie": "Systemintegration",
                "titel": "Datenübertragung zwischen Systemen automatisieren",
                "begruendung": (
                    "Die Beschreibung deutet auf manuelles Übertragen, Einpflegen, "
                    "Kopieren oder Abgleichen von Daten zwischen Systemen hin."
                ),
                "naechster_schritt": (
                    "Prüfen, ob eine Schnittstelle (API), eine Low-Code-Anbindung "
                    "oder eine regelbasierte Datenübertragung möglich ist."
                ),
            }
        )

    if _enthaelt_begriff(beschreibung, DOKUMENT_BEGRIFFE):
        vorschlaege.append(
            {
                "kategorie": "KI-Unterstützung",
                "titel": "Klassifikation oder Informationsextraktion prüfen",
                "begruendung": (
                    "Die Beschreibung nennt Dokumente, Rechnungen, PDFs, Anhänge "
                    "oder E-Mails, bei denen KI-Unterstützung bei Klassifikation "
                    "oder Informationsextraktion helfen kann."
                ),
                "naechster_schritt": (
                    "Testweise KI-gestützte Klassifikation oder Extraktion einsetzen "
                    "und unsichere Ergebnisse durch Menschen prüfen lassen."
                ),
            }
        )

    if manueller_jahresaufwand_stunden >= 50:
        vorschlaege.append(
            {
                "kategorie": "Pilotierung",
                "titel": "Abgegrenzten Pilotprozess starten",
                "begruendung": (
                    f"Mit rund {formatiere_dezimalzahl(manueller_jahresaufwand_stunden)} "
                    "Stunden manuellem Jahresaufwand lohnt sich ein klar "
                    "abgegrenzter Test."
                ),
                "naechster_schritt": (
                    "Pilotprozess festlegen, Zeitaufwand vor und nach der "
                    "Maßnahme messen und Ergebnis auswerten."
                ),
            }
        )

    if len(vorschlaege) < 2:
        vorhandene_kategorien = {v["kategorie"] for v in vorschlaege}

        if "Prozessoptimierung" not in vorhandene_kategorien:
            vorschlaege.append(
                {
                    "kategorie": "Prozessoptimierung",
                    "titel": "Prozessablauf regelmäßig überprüfen",
                    "begruendung": (
                        f"Der Prozess wird {formatiere_haeufigkeit(haeufigkeit)} mit "
                        f"einem manuellen Anteil von {manueller_anteil_prozent:.0f} % "
                        "durchgeführt und ist bereits weitgehend regelbasiert."
                    ),
                    "naechster_schritt": (
                        "Prozess in sechs bis zwölf Monaten erneut bewerten, falls "
                        "sich Häufigkeit oder Aufwand ändern."
                    ),
                }
            )

        if len(vorschlaege) < 2 and "Pilotierung" not in vorhandene_kategorien:
            vorschlaege.append(
                {
                    "kategorie": "Pilotierung",
                    "titel": "Aufwand im Blick behalten",
                    "begruendung": (
                        f"Der jährliche manuelle Aufwand liegt aktuell bei "
                        f"{formatiere_dezimalzahl(manueller_jahresaufwand_stunden)} "
                        "Stunden und damit unterhalb der Schwelle für eine "
                        "Pilotierung."
                    ),
                    "naechster_schritt": (
                        "Aufwand in regelmäßigen Abständen neu erfassen, um "
                        "Veränderungen frühzeitig zu erkennen."
                    ),
                }
            )

    return vorschlaege[:4]


# --- Markdown-Export ----------------------------------------------------

UMLAUT_ERSATZ: dict[str, str] = {
    "ä": "ae",
    "ö": "oe",
    "ü": "ue",
    "Ä": "Ae",
    "Ö": "Oe",
    "Ü": "Ue",
    "ß": "ss",
}


def erstelle_dateinamen(name: str) -> str:
    """Leitet aus dem Prozessnamen einen sicheren Dateinamen ohne Endung ab."""
    text = name.strip()
    for umlaut, ersatz in UMLAUT_ERSATZ.items():
        text = text.replace(umlaut, ersatz)
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = text.strip("_")
    if not text:
        text = "prozess"
    return f"processcheck_{text}.md"


def erstelle_markdown_bericht(
    name: str,
    beschreibung: str,
    haeufigkeit: str,
    dauer_minuten: float,
    manueller_anteil_prozent: float,
    wiederkehrend: bool,
    aufschluesselung: dict[str, float],
    engpaesse: list[dict[str, str]],
    vorschlaege: list[dict[str, str]],
) -> str:
    """Erstellt einen vollständigen Markdown-Bericht aus den Auswertungsergebnissen."""
    score = int(aufschluesselung["gesamtscore"])
    zeilen: list[str] = []

    zeilen.append(f"# ProcessCheck-Auswertung: {name}")
    zeilen.append("")

    zeilen.append("## Prozessdaten")
    zeilen.append(f"- **Beschreibung:** {beschreibung}")
    zeilen.append(f"- **Häufigkeit:** {formatiere_haeufigkeit(haeufigkeit)}")
    zeilen.append(
        f"- **Dauer pro Durchlauf:** {formatiere_dezimalzahl(dauer_minuten)} Minuten"
    )
    zeilen.append(
        f"- **Manueller Anteil:** {formatiere_dezimalzahl(manueller_anteil_prozent)} %"
    )
    zeilen.append(f"- **Wiederkehrend und regelbasiert:** {'Ja' if wiederkehrend else 'Nein'}")
    zeilen.append("")

    zeilen.append("## Automatisierungs-Score")
    zeilen.append(f"- **Score:** {score} / 100")
    zeilen.append(f"- **Einordnung:** {score_einordnung(score)}")
    zeilen.append("")

    zeilen.append("## Jährlicher Aufwand")
    zeilen.append(
        f"- **Jährlicher Gesamtaufwand:** "
        f"{formatiere_dezimalzahl(aufschluesselung['jahresaufwand_stunden'])} Stunden"
    )
    zeilen.append(
        f"- **Jährlicher manueller Aufwand:** "
        f"{formatiere_dezimalzahl(aufschluesselung['manueller_jahresaufwand_stunden'])} Stunden"
    )
    zeilen.append("")

    zeilen.append("## Wie der Score zustande kommt")
    zeilen.append(
        f"- Aufwandsteilwert (manueller Jahresaufwand, gedeckelt bei 100): "
        f"{formatiere_dezimalzahl(aufschluesselung['aufwand_teilwert'])} von 100 Punkten, "
        "gewichtet mit 50 %"
    )
    zeilen.append(
        f"- Manueller Anteil: "
        f"{formatiere_dezimalzahl(aufschluesselung['manueller_anteil_teilwert'])} von 100 "
        "Punkten, gewichtet mit 30 %"
    )
    zeilen.append(
        f"- Wiederholbarkeitsteilwert: "
        f"{formatiere_dezimalzahl(aufschluesselung['wiederholbarkeit_teilwert'])} von 100 "
        "Punkten, gewichtet mit 20 %"
    )
    zeilen.append("")

    zeilen.append("## Erkannte Engpässe")
    if engpaesse:
        for engpass in engpaesse:
            zeilen.append(f"- **{engpass['titel']}:** {engpass['begruendung']}")
    else:
        zeilen.append("Es wurden keine besonderen Engpässe erkannt.")
    zeilen.append("")

    zeilen.append("## Empfohlene nächste Schritte")
    for i, vorschlag in enumerate(vorschlaege, start=1):
        zeilen.append(f"### {i}. {vorschlag['kategorie']}: {vorschlag['titel']}")
        zeilen.append(f"- **Begründung:** {vorschlag['begruendung']}")
        zeilen.append(f"- **Nächster Schritt:** {vorschlag['naechster_schritt']}")
        zeilen.append("")

    zeilen.append("---")
    zeilen.append(
        "Diese Auswertung wurde regelbasiert aus den erfassten Eingaben erzeugt."
    )
    zeilen.append(
        "Sie ist eine erste Einschätzung und ersetzt keine vollständige "
        "Wirtschaftlichkeitsanalyse."
    )
    zeilen.append("")

    return "\n".join(zeilen)
