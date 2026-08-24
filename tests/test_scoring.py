"""Tests fuer scoring.py mit dem eingebauten unittest-Modul."""

import unittest

from scoring import (
    berechne_score,
    berechne_score_aufschluesselung,
    erkenne_engpaesse,
    erstelle_dateinamen,
    erstelle_markdown_bericht,
    erstelle_verbesserungsvorschlaege,
    formatiere_dezimalzahl,
    formatiere_haeufigkeit,
    score_einordnung,
)


class TestScoring(unittest.TestCase):
    def test_hohes_potenzial(self) -> None:
        score = berechne_score(
            haeufigkeit="taeglich",
            dauer_minuten=15,
            manueller_anteil_prozent=90,
            wiederkehrend=True,
        )
        self.assertGreaterEqual(score, 70)
        self.assertEqual(score_einordnung(score), "hohes Automatisierungspotenzial")

    def test_geringes_potenzial(self) -> None:
        score = berechne_score(
            haeufigkeit="selten",
            dauer_minuten=5,
            manueller_anteil_prozent=10,
            wiederkehrend=False,
        )
        self.assertLess(score, 40)
        self.assertEqual(score_einordnung(score), "geringes Automatisierungspotenzial")

    def test_score_wird_auf_0_bis_100_begrenzt(self) -> None:
        aufschluesselung = berechne_score_aufschluesselung(
            haeufigkeit="taeglich",
            dauer_minuten=10_000,
            manueller_anteil_prozent=100,
            wiederkehrend=True,
        )
        self.assertEqual(aufschluesselung["gesamtscore"], 100)
        self.assertLessEqual(aufschluesselung["aufwand_teilwert"], 100)

        score_bei_null = berechne_score(
            haeufigkeit="selten",
            dauer_minuten=0,
            manueller_anteil_prozent=0,
            wiederkehrend=False,
        )
        self.assertEqual(score_bei_null, 0)

    def test_ungueltige_haeufigkeit(self) -> None:
        with self.assertRaises(ValueError):
            berechne_score(
                haeufigkeit="jaehrlich",
                dauer_minuten=10,
                manueller_anteil_prozent=50,
                wiederkehrend=True,
            )

    def test_negative_dauer(self) -> None:
        with self.assertRaises(ValueError):
            berechne_score(
                haeufigkeit="taeglich",
                dauer_minuten=-5,
                manueller_anteil_prozent=50,
                wiederkehrend=True,
            )

    def test_manueller_anteil_ausserhalb_gueltigem_bereich(self) -> None:
        with self.assertRaises(ValueError):
            berechne_score(
                haeufigkeit="taeglich",
                dauer_minuten=10,
                manueller_anteil_prozent=150,
                wiederkehrend=True,
            )
        with self.assertRaises(ValueError):
            berechne_score(
                haeufigkeit="taeglich",
                dauer_minuten=10,
                manueller_anteil_prozent=-10,
                wiederkehrend=True,
            )


class TestFormatiereDezimalzahl(unittest.TestCase):
    def test_deutsche_dezimalformatierung(self) -> None:
        self.assertEqual(formatiere_dezimalzahl(62.5), "62,5")
        self.assertEqual(formatiere_dezimalzahl(56.25), "56,2")

    def test_ganzzahlige_werte_ohne_nachkommastelle(self) -> None:
        self.assertEqual(formatiere_dezimalzahl(15.0), "15")
        self.assertEqual(formatiere_dezimalzahl(90.0), "90")
        self.assertEqual(formatiere_dezimalzahl(0), "0")


class TestFormatiereHaeufigkeit(unittest.TestCase):
    def test_deutsche_haeufigkeitsanzeige(self) -> None:
        self.assertEqual(formatiere_haeufigkeit("taeglich"), "täglich")
        self.assertEqual(formatiere_haeufigkeit("woechentlich"), "wöchentlich")
        self.assertEqual(formatiere_haeufigkeit("monatlich"), "monatlich")
        self.assertEqual(formatiere_haeufigkeit("selten"), "selten")


class TestEngpassanalyse(unittest.TestCase):
    def test_hoher_manueller_aufwand_wird_erkannt(self) -> None:
        engpaesse = erkenne_engpaesse(
            haeufigkeit="taeglich",
            dauer_minuten=15,
            manueller_anteil_prozent=90,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=60,
        )
        titel = [e["titel"] for e in engpaesse]
        self.assertIn("Hoher manueller Anteil", titel)
        self.assertIn("Hoher jährlicher Zeitaufwand", titel)

    def test_engpass_zeigt_deutsche_haeufigkeit_an(self) -> None:
        engpaesse = erkenne_engpaesse(
            haeufigkeit="woechentlich",
            dauer_minuten=15,
            manueller_anteil_prozent=10,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=1,
        )
        wiederholungsfrequenz = next(
            e for e in engpaesse if e["titel"] == "Hohe Wiederholungsfrequenz"
        )
        self.assertIn("wöchentlich", wiederholungsfrequenz["begruendung"])
        self.assertNotIn("woechentlich", wiederholungsfrequenz["begruendung"])

    def test_geringe_standardisierung_wird_erkannt(self) -> None:
        engpaesse = erkenne_engpaesse(
            haeufigkeit="selten",
            dauer_minuten=5,
            manueller_anteil_prozent=10,
            wiederkehrend=False,
            manueller_jahresaufwand_stunden=0.3,
        )
        titel = [e["titel"] for e in engpaesse]
        self.assertIn("Geringe Standardisierung", titel)


class TestVerbesserungsvorschlaege(unittest.TestCase):
    def test_ki_vorschlag_bei_dokumentbezogenen_schluesselwoertern(self) -> None:
        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung="Eingehende Rechnungen als PDF-Anhang pruefen.",
            haeufigkeit="woechentlich",
            dauer_minuten=20,
            manueller_anteil_prozent=60,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=17,
        )
        kategorien = [v["kategorie"] for v in vorschlaege]
        self.assertIn("KI-Unterstützung", kategorien)

    def test_integrationsvorschlag_bei_manueller_datenuebertragung(self) -> None:
        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung="Daten aus dem CRM werden manuell in SAP eingepflegt.",
            haeufigkeit="woechentlich",
            dauer_minuten=20,
            manueller_anteil_prozent=60,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=17,
        )
        kategorien = [v["kategorie"] for v in vorschlaege]
        self.assertIn("Systemintegration", kategorien)
        integration = next(v for v in vorschlaege if v["kategorie"] == "Systemintegration")
        self.assertEqual(
            integration["titel"], "Datenübertragung zwischen Systemen automatisieren"
        )

    def test_automatisierungsvorschlag_zeigt_deutsche_haeufigkeit_an(self) -> None:
        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung="Standardfreigabe pruefen.",
            haeufigkeit="taeglich",
            dauer_minuten=10,
            manueller_anteil_prozent=20,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=5,
        )
        automatisierung = next(
            v for v in vorschlaege if v["kategorie"] == "Klassische Automatisierung"
        )
        self.assertIn("täglich", automatisierung["begruendung"])
        self.assertNotIn("taeglich", automatisierung["begruendung"])
        self.assertIn("Low-Code-Lösung", automatisierung["naechster_schritt"])

    def test_ki_vorschlag_hat_korrekten_titel(self) -> None:
        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung="Eingehende Rechnungen als PDF-Anhang pruefen.",
            haeufigkeit="woechentlich",
            dauer_minuten=20,
            manueller_anteil_prozent=60,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=17,
        )
        ki_vorschlag = next(v for v in vorschlaege if v["kategorie"] == "KI-Unterstützung")
        self.assertEqual(
            ki_vorschlag["titel"], "Klassifikation oder Informationsextraktion prüfen"
        )

    def test_keine_duplikate_und_maximal_vier_vorschlaege(self) -> None:
        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung=(
                "Rechnungen als PDF-Anhang per E-Mail werden geprueft, Daten "
                "werden abgeglichen und in SAP eingepflegt."
            ),
            haeufigkeit="taeglich",
            dauer_minuten=45,
            manueller_anteil_prozent=90,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=180,
        )
        self.assertLessEqual(len(vorschlaege), 4)
        kategorien = [v["kategorie"] for v in vorschlaege]
        self.assertEqual(len(kategorien), len(set(kategorien)))

    def test_sinnvolle_rueckmeldung_bei_geringem_potenzial(self) -> None:
        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung="Gelegentliche Rueckfrage per Telefon klaeren.",
            haeufigkeit="selten",
            dauer_minuten=5,
            manueller_anteil_prozent=10,
            wiederkehrend=True,
            manueller_jahresaufwand_stunden=0.3,
        )
        self.assertGreaterEqual(len(vorschlaege), 2)
        self.assertLessEqual(len(vorschlaege), 4)
        kategorien = [v["kategorie"] for v in vorschlaege]
        self.assertEqual(len(kategorien), len(set(kategorien)))


class TestMarkdownBericht(unittest.TestCase):
    def _erstelle_bericht(self) -> str:
        haeufigkeit = "taeglich"
        dauer_minuten = 15
        manueller_anteil_prozent = 90
        wiederkehrend = True
        beschreibung = (
            "Eingehende Rechnungen als PDF-Anhang pruefen und Daten in SAP "
            "einpflegen."
        )
        aufschluesselung = berechne_score_aufschluesselung(
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=wiederkehrend,
        )
        engpaesse = erkenne_engpaesse(
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=wiederkehrend,
            manueller_jahresaufwand_stunden=aufschluesselung[
                "manueller_jahresaufwand_stunden"
            ],
        )
        vorschlaege = erstelle_verbesserungsvorschlaege(
            beschreibung=beschreibung,
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=wiederkehrend,
            manueller_jahresaufwand_stunden=aufschluesselung[
                "manueller_jahresaufwand_stunden"
            ],
        )
        return erstelle_markdown_bericht(
            name="Eingangsrechnungen prüfen und erfassen",
            beschreibung=beschreibung,
            haeufigkeit=haeufigkeit,
            dauer_minuten=dauer_minuten,
            manueller_anteil_prozent=manueller_anteil_prozent,
            wiederkehrend=wiederkehrend,
            aufschluesselung=aufschluesselung,
            engpaesse=engpaesse,
            vorschlaege=vorschlaege,
        )

    def test_enthaelt_alle_erforderlichen_ueberschriften(self) -> None:
        bericht = self._erstelle_bericht()
        erwartete_ueberschriften = [
            "# ProcessCheck-Auswertung: Eingangsrechnungen prüfen und erfassen",
            "## Prozessdaten",
            "## Automatisierungs-Score",
            "## Jährlicher Aufwand",
            "## Wie der Score zustande kommt",
            "## Erkannte Engpässe",
            "## Empfohlene nächste Schritte",
        ]
        for ueberschrift in erwartete_ueberschriften:
            self.assertIn(ueberschrift, bericht)

    def test_enthaelt_prozessdaten_engpaesse_und_vorschlaege(self) -> None:
        bericht = self._erstelle_bericht()
        self.assertIn("Eingehende Rechnungen als PDF-Anhang", bericht)
        self.assertIn("Hoher manueller Anteil", bericht)
        self.assertIn("Hohe Wiederholungsfrequenz", bericht)
        self.assertIn("KI-Unterstützung", bericht)
        self.assertIn("Systemintegration", bericht)
        self.assertIn("Nächster Schritt", bericht)
        self.assertIn("regelbasiert", bericht)
        self.assertIn("Wirtschaftlichkeitsanalyse", bericht)

    def test_deutsche_dezimal_und_haeufigkeitsdarstellung(self) -> None:
        bericht = self._erstelle_bericht()
        self.assertIn("täglich", bericht)
        self.assertNotIn("taeglich", bericht)
        self.assertIn("62,5 Stunden", bericht)
        self.assertNotIn("62.5", bericht)


class TestErstelleDateinamen(unittest.TestCase):
    def test_einfacher_name(self) -> None:
        self.assertEqual(
            erstelle_dateinamen("Eingangsrechnungen prüfen und erfassen"),
            "processcheck_eingangsrechnungen_pruefen_und_erfassen.md",
        )

    def test_umlaute_leerzeichen_und_sonderzeichen(self) -> None:
        dateiname = erstelle_dateinamen("Über/Prüfung: Größe & Änderung?!")
        self.assertTrue(dateiname.startswith("processcheck_"))
        self.assertTrue(dateiname.endswith(".md"))
        self.assertNotIn(" ", dateiname)
        self.assertNotIn("/", dateiname)
        self.assertNotIn(":", dateiname)
        self.assertNotIn("ü", dateiname)
        self.assertNotIn("ö", dateiname)
        self.assertNotIn("ä", dateiname)

    def test_leerer_name_erzeugt_fallback(self) -> None:
        self.assertEqual(erstelle_dateinamen("   "), "processcheck_prozess.md")


if __name__ == "__main__":
    unittest.main()
