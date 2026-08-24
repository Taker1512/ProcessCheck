"""Ein fiktiver Beispielprozess zum Ausprobieren der Anwendung."""

BEISPIEL_PROZESS: dict[str, object] = {
    "name": "Rechnungspruefung",
    "beschreibung": (
        "Eingehende Rechnungen werden per E-Mail empfangen, manuell in das "
        "Buchhaltungssystem uebertragen, mit der Bestellung abgeglichen und "
        "anschliessend zur Freigabe an die Teamleitung weitergeleitet."
    ),
    "haeufigkeit": "taeglich",
    "dauer_minuten": 20,
    "manueller_anteil_prozent": 80,
    "wiederkehrend": True,
}
