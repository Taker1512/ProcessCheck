"""Ein fiktiver Beispielprozess zum Ausprobieren der Anwendung."""

BEISPIEL_PROZESS: dict[str, object] = {
    "name": "Eingangsrechnungen prüfen und erfassen",
    "beschreibung": (
        "Eingehende Rechnungen aus E-Mail-Anhängen öffnen, Pflichtangaben "
        "prüfen, Lieferantendaten abgleichen, Rechnungsdaten übertragen und "
        "zur Freigabe weiterleiten."
    ),
    "haeufigkeit": "taeglich",
    "dauer_minuten": 15,
    "manueller_anteil_prozent": 90,
    "wiederkehrend": True,
}
