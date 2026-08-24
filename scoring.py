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
