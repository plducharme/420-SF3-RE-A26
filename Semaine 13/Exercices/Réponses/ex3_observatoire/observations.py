# Modèle de l'observatoire météo : chargement et calculs avec pandas et numpy (aucune dépendance à PySide6)
import numpy as np
import pandas as pd
from pandas import DataFrame, Series

COLONNES_REQUISES = ["date", "station", "temperature", "precipitations", "humidite"]
COLONNES_NUMERIQUES = ["temperature", "precipitations", "humidite"]


class FichierObservationsInvalide(Exception):
    # Levée lorsque le fichier ne peut pas être utilisé (illisible, colonnes manquantes, aucune ligne valide)
    pass


def charger_observations(chemin: str) -> tuple[DataFrame, int]:
    # Retourne le DataFrame nettoyé et le nombre de lignes rejetées
    try:
        df = pd.read_csv(chemin)
    except (OSError, UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as erreur:
        raise FichierObservationsInvalide(f"Impossible de lire le fichier : {erreur}")

    # Vérifie la présence de toutes les colonnes attendues
    manquantes = [colonne for colonne in COLONNES_REQUISES if colonne not in df.columns]
    if manquantes:
        raise FichierObservationsInvalide(f"Colonnes manquantes : {', '.join(manquantes)}")

    # errors="coerce" remplace les valeurs invalides par NaN / NaT au lieu de lever une exception
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    for colonne in COLONNES_NUMERIQUES:
        df[colonne] = pd.to_numeric(df[colonne], errors="coerce")

    # Retire les lignes incomplètes et compte combien ont été rejetées
    nb_avant = len(df)
    df = df.dropna(subset=COLONNES_REQUISES)
    nb_rejetees = nb_avant - len(df)

    if df.empty:
        raise FichierObservationsInvalide("Le fichier ne contient aucune observation valide.")
    return df, nb_rejetees


def filtrer_station(df: DataFrame, station: str) -> DataFrame:
    return df[df["station"] == station].sort_values("date")


def resume_mensuel(df_station: DataFrame, colonne: str) -> Series:
    # Les précipitations s'additionnent sur un mois; les autres grandeurs se moyennent
    operation = "sum" if colonne == "precipitations" else "mean"
    return df_station.groupby(df_station["date"].dt.month)[colonne].agg(operation)


def statistiques(serie: Series) -> dict:
    # Calcule les statistiques descriptives avec numpy
    valeurs = serie.to_numpy(dtype=float)
    return {
        "minimum": float(np.min(valeurs)),
        "maximum": float(np.max(valeurs)),
        "moyenne": float(np.mean(valeurs)),
        "ecart_type": float(np.std(valeurs)),
    }
