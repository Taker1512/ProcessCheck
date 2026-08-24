# ProcessCheck

ProcessCheck ist eine kleine lokale Webanwendung zur strukturierten Ersteinschätzung von Geschäftsprozessen. Sie bewertet den beschriebenen Gesamtprozess und zeigt, wo Automatisierungs- oder KI-Potenzial bestehen könnte.

## Ausgangsproblem und Ziel

In vielen Teams gibt es keine einheitliche, nachvollziehbare Methode, um schnell einzuschätzen, welche Prozesse sich für Automatisierung oder KI-Unterstützung eignen. ProcessCheck bietet dafür eine einfache, regelbasierte Ersteinschätzung: Eine Prozessbeschreibung wird erfasst, ein Automatisierungs-Score berechnet und daraus werden Engpässe und konkrete nächste Schritte abgeleitet.

## Funktionen des MVP

- Erfassung einer Prozessbeschreibung inklusive Häufigkeit, Bearbeitungsdauer, manuellem Anteil sowie Wiederholbarkeit und Regelbasiertheit
- Berechnung eines nachvollziehbaren Automatisierungs-Scores von 0 bis 100
- Anzeige der Teilwerte, aus denen sich der Score zusammensetzt
- Erkennung möglicher Engpässe anhand fester Schwellenwerte
- Regelbasierte, priorisierte Verbesserungsvorschläge
- Ein Beispielprozess zum schnellen Ausprobieren
- Export der Auswertung als Markdown-Datei

## Wie der Score berechnet wird

Der Automatisierungs-Score ist eine regelbasierte, transparente Kennzahl aus drei gewichteten Teilwerten:

1. **Aufwandsteilwert (Gewicht 50 %):** der jährliche manuelle Aufwand in Stunden, wobei eine Stunde jährlicher manueller Arbeit einem Punkt entspricht, begrenzt auf 100 Punkte. Er ergibt sich aus Häufigkeit, Bearbeitungsdauer und manuellem Anteil.
2. **Anteil manueller Arbeit (Gewicht 30 %):** der angegebene manuelle Anteil in Prozent.
3. **Wiederholbarkeit (Gewicht 20 %):** 100 Punkte, wenn der Ablauf wiederkehrend und weitgehend regelbasiert ist, sonst 0 Punkte.

Der Gesamtscore ist die gewichtete Summe dieser drei Teilwerte, gerundet und auf den Bereich 0 bis 100 begrenzt. Alle Teilwerte werden in der Anwendung und im exportierten Bericht offen ausgewiesen, sodass jeder Schritt der Berechnung nachvollziehbar bleibt.

Die abgeleiteten Verbesserungsvorschläge unterscheiden bewusst zwischen unterschiedlichen Arten von Maßnahmen:

- **Klassische Automatisierung:** Workflow- oder Low-Code-Lösungen für regelbasierte, wiederkehrende Abläufe
- **Systemintegration:** automatisierte Datenübertragung zwischen Systemen statt manueller Übertragung
- **KI-Unterstützung:** z. B. Klassifikation oder Informationsextraktion bei dokumentbasierten Tätigkeiten
- **Prozessstandardisierung:** Dokumentation und Vereinheitlichung, wenn ein Ablauf noch nicht wiederkehrend und regelbasiert ist
- **Pilotierung:** ein klar abgegrenzter Testlauf mit Vorher-Nachher-Messung bei entsprechend hohem manuellem Jahresaufwand

Welche Kategorien vorgeschlagen werden, hängt von den Eingaben und einfachen Schlüsselwörtern in der Prozessbeschreibung ab.

## Verwendete Technologien

- Python 3.14
- Streamlit
- Eingebautes `unittest`-Modul für Tests

Es werden bewusst nur wenige Abhängigkeiten verwendet.

## Lokale Installation unter Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Start der Anwendung

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Die Anwendung öffnet sich anschließend im Browser unter `http://localhost:8501`.

## Ausführung der Unit-Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## Projektstruktur

```
ProcessCheck/
├── app.py                 Streamlit-Oberfläche
├── scoring.py              Score-Berechnung, Engpassanalyse, Vorschläge, Markdown-Export
├── example_data.py         Beispielprozess für die Anwendung
├── tests/
│   └── test_scoring.py     Unit-Tests für scoring.py
├── requirements.txt
├── .gitignore
├── CLAUDE.md               Projektkontext und Arbeitsweise für Claude Code
└── README.md
```

## Datenschutz

ProcessCheck verarbeitet alle Eingaben ausschließlich lokal im Arbeitsspeicher der laufenden Anwendung. Es findet keine Anbindung an externe APIs statt, es werden keine Zugangsdaten benötigt und es erfolgt keine dauerhafte Speicherung von Eingaben. Der Markdown-Export wird direkt im Browser zum Download angeboten.

## Grenzen

ProcessCheck liefert eine regelbasierte Ersteinschätzung anhand fester Schwellenwerte und Gewichtungen. Sie ist keine wissenschaftlich validierte Bewertungsmethode und ersetzt keine vollständige Wirtschaftlichkeitsanalyse. Die Anwendung selbst nutzt keine generative KI; sie weist lediglich regelbasiert auf Themenfelder hin, in denen KI-Unterstützung sinnvoll sein könnte.

## Mögliche Weiterentwicklungen

- Speicherung mehrerer Prozessauswertungen zum Vergleich
- Zusätzliche Eingabefelder, z. B. beteiligte Systeme oder Personen
- Differenziertere Gewichtung je nach Prozesskategorie
- Mehrsprachige Oberfläche
- Konfigurierbare Gewichtungen und Schwellenwerte
- Kosten-Nutzen- beziehungsweise ROI-Betrachtung
- Optionale LLM-gestützte Textanalyse unter Beachtung von Datenschutz und menschlicher Kontrolle

## Entstehung

ProcessCheck ist als kompaktes Lern- und Portfolio-Projekt für den praktischen Einstieg in Claude Code entstanden. Zielsetzung, Funktionsumfang, Bewertungslogik und Qualitätsprüfung wurden dabei iterativ festgelegt und überprüft. Claude Code wurde als Unterstützung bei Implementierung, Tests und Überarbeitung eingesetzt; Anforderungen, Entscheidungen und Abnahme der einzelnen Schritte lagen beim Projektverantwortlichen.
