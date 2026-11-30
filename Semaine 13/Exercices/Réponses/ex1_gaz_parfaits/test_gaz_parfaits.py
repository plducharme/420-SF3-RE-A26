import unittest

from gaz_parfaits import GazParfait, ValeurPhysiqueInvalide, convertir_en_kelvin, convertir_depuis_kelvin


class TestConversions(unittest.TestCase):

    def test_celsius_vers_kelvin(self):
        self.assertAlmostEqual(convertir_en_kelvin(25, "°C"), 298.15)

    def test_fahrenheit_vers_kelvin(self):
        # 32 °F correspond au point de congélation de l'eau
        self.assertAlmostEqual(convertir_en_kelvin(32, "°F"), 273.15)

    def test_aller_retour(self):
        # Convertir puis reconvertir doit redonner la valeur de départ
        kelvin = convertir_en_kelvin(-40, "°F")
        self.assertAlmostEqual(convertir_depuis_kelvin(kelvin, "°F"), -40)

    def test_sous_le_zero_absolu(self):
        with self.assertRaises(ValeurPhysiqueInvalide):
            convertir_en_kelvin(-300, "°C")

    def test_unite_inconnue(self):
        with self.assertRaises(ValueError):
            convertir_en_kelvin(10, "°R")


class TestGazParfait(unittest.TestCase):

    def test_volume_molaire_tpn(self):
        # Une mole de gaz à 0 °C et 101,325 kPa occupe environ 22,4 L
        gaz = GazParfait(pression=101.325, temperature=273.15, moles=1)
        self.assertAlmostEqual(gaz.calculer("volume"), 22.41, places=2)
        self.assertAlmostEqual(gaz.volume, 22.41, places=2)

    def test_pression(self):
        gaz = GazParfait(volume=10, temperature=300, moles=2)
        self.assertAlmostEqual(gaz.calculer("pression"), 2 * 8.314 * 300 / 10)

    def test_temperature(self):
        gaz = GazParfait(pression=200, volume=24.942, moles=2)
        self.assertAlmostEqual(gaz.calculer("temperature"), 300, places=2)

    def test_moles(self):
        gaz = GazParfait(pression=101.325, volume=22.414, temperature=273.15)
        self.assertAlmostEqual(gaz.calculer("moles"), 1.0, places=3)

    def test_valeur_manquante(self):
        gaz = GazParfait(pression=100, temperature=300)
        with self.assertRaises(ValeurPhysiqueInvalide):
            gaz.calculer("volume")

    def test_valeur_negative(self):
        gaz = GazParfait(pression=-5, temperature=300, moles=1)
        with self.assertRaises(ValeurPhysiqueInvalide):
            gaz.calculer("volume")

    def test_inconnue_invalide(self):
        gaz = GazParfait(1, 1, 1, 1)
        with self.assertRaises(ValueError):
            gaz.calculer("masse")


if __name__ == "__main__":
    unittest.main()
