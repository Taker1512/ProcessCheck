"""Tests fuer scoring.py mit dem eingebauten unittest-Modul."""

import unittest

from scoring import berechne_score, berechne_score_aufschluesselung, score_einordnung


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


if __name__ == "__main__":
    unittest.main()
