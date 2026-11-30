import os
import unittest

from observations import (FichierObservationsInvalide, charger_observations, filtrer_station, resume_mensuel,
                          statistiques)

DONNEES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "donnees")


class TestObservations(unittest.TestCase):

    def test_chargement_valide(self):
        df, nb_rejetees = charger_observations(os.path.join(DONNEES, "observations_2025.csv"))
        self.assertEqual(len(df), 3 * 365)
        self.assertEqual(nb_rejetees, 0)

    def test_lignes_invalides_rejetees(self):
        df, nb_rejetees = charger_observations(os.path.join(DONNEES, "observations_erreurs.csv"))
        self.assertEqual(nb_rejetees, 4)
        self.assertEqual(len(df), 56)

    def test_colonne_manquante(self):
        with self.assertRaises(FichierObservationsInvalide):
            charger_observations(os.path.join(DONNEES, "observations_incompletes.csv"))

    def test_fichier_inexistant(self):
        with self.assertRaises(FichierObservationsInvalide):
            charger_observations(os.path.join(DONNEES, "nexiste_pas.csv"))

    def test_resume_mensuel(self):
        df, _ = charger_observations(os.path.join(DONNEES, "observations_2025.csv"))
        df_station = filtrer_station(df, "Rimouski")
        resume = resume_mensuel(df_station, "temperature")
        self.assertEqual(len(resume), 12)
        # Juillet doit être plus chaud que janvier
        self.assertGreater(resume[7], resume[1])

    def test_statistiques(self):
        df, _ = charger_observations(os.path.join(DONNEES, "observations_2025.csv"))
        stats = statistiques(df["humidite"])
        self.assertLessEqual(stats["minimum"], stats["moyenne"])
        self.assertLessEqual(stats["moyenne"], stats["maximum"])


if __name__ == "__main__":
    unittest.main()
