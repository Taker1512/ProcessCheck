"""Tests fuer scoring.py mit dem eingebauten unittest-Modul."""

import unittest

from scoring import (
    berechne_score,
    berechne_score_aufschluesselung,
    erkenne_engpaesse,
    erstelle_verbesserungsvorschlaege,
    formatiere_dezimalzahl,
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
        self.assertEqual(formatiere_dezimalzahl(0), "0,0")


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


if __name__ == "__main__":
    unittest.main()
