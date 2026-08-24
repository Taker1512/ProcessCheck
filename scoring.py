"""ProcessCheck – regelbasierte Berechnung des Automatisierungs-Scores."""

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
    """Prueft die Eingaben und wirft ValueError mit verstaendlicher Meldung."""
    if haeufigkeit not in AUSFUEHRUNGEN_PRO_JAHR:
        gueltige = ", ".join(AUSFUEHRUNGEN_PRO_JAHR)
        raise ValueError(f"Ungueltige Haeufigkeit '{haeufigkeit}'. Gueltig sind: {gueltige}.")
    if dauer_minuten < 0:
        raise ValueError("Die Dauer pro Durchlauf darf nicht negativ sein.")
    if not 0 <= manueller_anteil_prozent <= 100:
        raise ValueError("Der manuelle Anteil muss zwischen 0 und 100 Prozent liegen.")


def berechne_jahresaufwand_stunden(haeufigkeit: str, dauer_minuten: float) -> float:
    """Jaehrlicher Gesamtaufwand in Stunden = Ausfuehrungen pro Jahr x Dauer / 60."""
    ausfuehrungen = AUSFUEHRUNGEN_PRO_JAHR[haeufigkeit]
    return ausfuehrungen * dauer_minuten / 60


def berechne_manuellen_jahresaufwand_stunden(
    jahresaufwand_stunden: float, manueller_anteil_prozent: float
) -> float:
    """Jaehrlicher manueller Aufwand = Gesamtaufwand x manueller Anteil / 100."""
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
    """Gibt nur den Gesamtscore (0-100) zurueck."""
    aufschluesselung = berechne_score_aufschluesselung(
        haeufigkeit, dauer_minuten, manueller_anteil_prozent, wiederkehrend
    )
    return int(aufschluesselung["gesamtscore"])


def score_einordnung(score: int) -> str:
    """Ordnet den Score in eine verstaendliche Kategorie ein."""
    if score < 40:
        return "geringes Automatisierungspotenzial"
    if score < 70:
        return "mittleres Automatisierungspotenzial"
    return "hohes Automatisierungspotenzial"


# --- Engpassanalyse ---------------------------------------------------

HAEUFIGE_HAEUFIGKEITEN = ("taeglich", "woechentlich")


def formatiere_dezimalzahl(wert: float) -> str:
    """Formatiert eine Zahl mit maximal einer Nachkommastelle und Komma (de)."""
    return f"{wert:.1f}".replace(".", ",")


def erkenne_engpaesse(
    haeufigkeit: str,
    dauer_minuten: float,
    manueller_anteil_prozent: float,
    wiederkehrend: bool,
    manueller_jahresaufwand_stunden: float,
) -> list[dict[str, str]]:
    """Erkennt regelbasiert moegliche Engpaesse anhand fester Schwellenwerte."""
    engpaesse: list[dict[str, str]] = []

    if manueller_anteil_prozent >= 70:
        engpaesse.append(
            {
                "titel": "Hoher manueller Anteil",
                "begruendung": (
                    f"{manueller_anteil_prozent:.0f} % des Prozesses werden manuell "
                    "durchgefuehrt."
                ),
            }
        )

    if manueller_jahresaufwand_stunden >= 50:
        engpaesse.append(
            {
                "titel": "Hoher jaehrlicher Zeitaufwand",
                "begruendung": (
                    f"Der manuelle Aufwand betraegt rund "
                    f"{formatiere_dezimalzahl(manueller_jahresaufwand_stunden)} "
                    "Stunden pro Jahr."
                ),
            }
        )

    if haeufigkeit in HAEUFIGE_HAEUFIGKEITEN:
        engpaesse.append(
            {
                "titel": "Hohe Wiederholungsfrequenz",
                "begruendung": f"Der Prozess wird {haeufigkeit} durchgefuehrt.",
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


# --- Verbesserungsvorschlaege ------------------------------------------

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
    """Erstellt regelbasierte, priorisierte Verbesserungsvorschlaege (2 bis 4)."""
    vorschlaege: list[dict[str, str]] = []

    if not wiederkehrend:
        vorschlaege.append(
            {
                "kategorie": "Prozessoptimierung",
                "titel": "Prozessschritte dokumentieren und vereinheitlichen",
                "begruendung": (
                    "Der Ablauf ist noch nicht durchgaengig wiederkehrend und "
                    "regelbasiert, daher ist eine Standardisierung die Grundlage "
                    "fuer weitere Massnahmen."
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
                "kategorie": "klassische Automatisierung",
                "titel": "Workflow-Automatisierung pruefen",
                "begruendung": (
                    f"Der Prozess laeuft {haeufigkeit} und weitgehend regelbasiert ab, "
                    "was sich fuer automatische Weiterleitung, Benachrichtigungen "
                    "oder eine Low-Code-Loesung eignet."
                ),
                "naechster_schritt": (
                    "Wiederkehrende Teilschritte identifizieren und mit einer "
                    "Workflow- oder Low-Code-Loesung automatisieren."
                ),
            }
        )

    if _enthaelt_begriff(beschreibung, INTEGRATIONS_BEGRIFFE):
        vorschlaege.append(
            {
                "kategorie": "Systemintegration",
                "titel": "Datenuebertragung zwischen Systemen automatisieren",
                "begruendung": (
                    "Die Beschreibung deutet auf manuelles Uebertragen, Einpflegen, "
                    "Kopieren oder Abgleichen von Daten zwischen Systemen hin."
                ),
                "naechster_schritt": (
                    "Pruefen, ob eine Schnittstelle (API), eine Low-Code-Anbindung "
                    "oder eine regelbasierte Datenuebertragung moeglich ist."
                ),
            }
        )

    if _enthaelt_begriff(beschreibung, DOKUMENT_BEGRIFFE):
        vorschlaege.append(
            {
                "kategorie": "KI-Unterstützung",
                "titel": "Klassifikation oder Informationsextraktion pruefen",
                "begruendung": (
                    "Die Beschreibung nennt Dokumente, Rechnungen, PDFs, Anhaenge "
                    "oder E-Mails, bei denen KI-Unterstuetzung bei Klassifikation "
                    "oder Informationsextraktion helfen kann."
                ),
                "naechster_schritt": (
                    "Testweise KI-gestuetzte Klassifikation oder Extraktion einsetzen "
                    "und unsichere Ergebnisse durch Menschen pruefen lassen."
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
                    "Massnahme messen und Ergebnis auswerten."
                ),
            }
        )

    if len(vorschlaege) < 2:
        vorhandene_kategorien = {v["kategorie"] for v in vorschlaege}

        if "Prozessoptimierung" not in vorhandene_kategorien:
            vorschlaege.append(
                {
                    "kategorie": "Prozessoptimierung",
                    "titel": "Prozessablauf regelmaessig ueberpruefen",
                    "begruendung": (
                        f"Der Prozess wird {haeufigkeit} mit einem manuellen Anteil "
                        f"von {manueller_anteil_prozent:.0f} % durchgefuehrt und ist "
                        "bereits weitgehend regelbasiert."
                    ),
                    "naechster_schritt": (
                        "Prozess in sechs bis zwoelf Monaten erneut bewerten, falls "
                        "sich Haeufigkeit oder Aufwand aendern."
                    ),
                }
            )

        if len(vorschlaege) < 2 and "Pilotierung" not in vorhandene_kategorien:
            vorschlaege.append(
                {
                    "kategorie": "Pilotierung",
                    "titel": "Aufwand im Blick behalten",
                    "begruendung": (
                        f"Der jaehrliche manuelle Aufwand liegt aktuell bei "
                        f"{formatiere_dezimalzahl(manueller_jahresaufwand_stunden)} "
                        "Stunden und damit unterhalb der Schwelle fuer eine "
                        "Pilotierung."
                    ),
                    "naechster_schritt": (
                        "Aufwand in regelmaessigen Abstaenden neu erfassen, um "
                        "Veraenderungen fruehzeitig zu erkennen."
                    ),
                }
            )

    return vorschlaege[:4]
