"""Ein fiktiver Beispielprozess zum Ausprobieren der Anwendung."""

BEISPIEL_PROZESS: dict[str, object] = {
    "name": "Eingangsrechnungen pruefen und erfassen",
    "beschreibung": (
        "Eingehende Rechnungen aus E-Mail-Anhaengen oeffnen, Pflichtangaben "
        "pruefen, Lieferantendaten abgleichen, Rechnungsdaten uebertragen und "
        "zur Freigabe weiterleiten."
    ),
    "haeufigkeit": "taeglich",
    "dauer_minuten": 15,
    "manueller_anteil_prozent": 90,
    "wiederkehrend": True,
}
