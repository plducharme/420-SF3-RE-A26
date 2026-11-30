# Modèle de la calculatrice des gaz parfaits (PV = nRT)
# Aucune dépendance à PySide6 : ce module peut être testé seul avec unittest.

# Constante des gaz parfaits exprimée en kPa·L/(mol·K)
R = 8.314


class ValeurPhysiqueInvalide(Exception):
    # Levée lorsqu'une grandeur n'a pas de sens physique (valeur manquante, nulle ou négative, sous le zéro absolu)
    pass


def convertir_en_kelvin(valeur: float, unite: str) -> float:
    # Convertit une température dans l'unité donnée vers des kelvins
    if unite == "K":
        kelvin = valeur
    elif unite == "°C":
        kelvin = valeur + 273.15
    elif unite == "°F":
        kelvin = (valeur - 32) * 5 / 9 + 273.15
    else:
        raise ValueError(f"Unité de température inconnue : {unite}")

    # Une température absolue doit être strictement positive
    if kelvin <= 0:
        raise ValeurPhysiqueInvalide("La température doit être supérieure au zéro absolu.")
    return kelvin


def convertir_depuis_kelvin(kelvin: float, unite: str) -> float:
    # Opération inverse de convertir_en_kelvin, utile pour afficher un résultat dans l'unité choisie
    if unite == "K":
        return kelvin
    if unite == "°C":
        return kelvin - 273.15
    if unite == "°F":
        return (kelvin - 273.15) * 9 / 5 + 32
    raise ValueError(f"Unité de température inconnue : {unite}")


class GazParfait:

    def __init__(self, pression: float | None = None, volume: float | None = None,
                 temperature: float | None = None, moles: float | None = None):
        # Unités : pression en kPa, volume en L, température en K, quantité en mol
        self.pression = pression
        self.volume = volume
        self.temperature = temperature
        self.moles = moles

    def calculer(self, inconnue: str) -> float:
        # Regroupe les grandeurs pour pouvoir valider les trois grandeurs connues dans une boucle
        grandeurs = {"pression": self.pression, "volume": self.volume,
                     "temperature": self.temperature, "moles": self.moles}
        if inconnue not in grandeurs:
            raise ValueError(f"Grandeur inconnue : {inconnue}")

        # Valide chaque grandeur connue avant de faire le calcul
        for nom, valeur in grandeurs.items():
            if nom == inconnue:
                continue
            if valeur is None:
                raise ValeurPhysiqueInvalide(f"La grandeur « {nom} » est manquante.")
            if valeur <= 0:
                raise ValeurPhysiqueInvalide(f"La grandeur « {nom} » doit être strictement positive.")

        # Isole l'inconnue dans PV = nRT et met à jour l'attribut correspondant
        if inconnue == "pression":
            self.pression = self.moles * R * self.temperature / self.volume
            return self.pression
        if inconnue == "volume":
            self.volume = self.moles * R * self.temperature / self.pression
            return self.volume
        if inconnue == "temperature":
            self.temperature = self.pression * self.volume / (self.moles * R)
            return self.temperature
        self.moles = self.pression * self.volume / (R * self.temperature)
        return self.moles
