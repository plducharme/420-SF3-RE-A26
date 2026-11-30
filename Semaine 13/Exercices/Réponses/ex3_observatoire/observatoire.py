import logging
import os

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QApplication, QMainWindow, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                               QComboBox, QRadioButton, QButtonGroup, QMenu, QFileDialog, QMessageBox)

from observations import (FichierObservationsInvalide, charger_observations, filtrer_station, resume_mensuel,
                          statistiques)

logger = logging.getLogger(__name__)

# Nom affiché -> (colonne du DataFrame, unité)
VARIABLES = {
    "Température": ("temperature", "°C"),
    "Précipitations": ("precipitations", "mm"),
    "Humidité relative": ("humidite", "%"),
}
NOMS_MOIS = ["jan", "fév", "mar", "avr", "mai", "juin", "juil", "août", "sep", "oct", "nov", "déc"]
# Dossier des données, relatif à ce fichier, pour ouvrir le QFileDialog au bon endroit
DOSSIER_DONNEES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "donnees")


class Observatoire(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Observatoire météo")
        self.resize(900, 650)
        logging.basicConfig(filename="observatoire.log", level=logging.INFO,
                            format="%(asctime)s:%(levelname)s:%(message)s", encoding="utf8")

        self.df = None

        cadre = QFrame()
        self.setCentralWidget(cadre)
        disposition = QVBoxLayout()
        cadre.setLayout(disposition)

        # Menu Fichier
        menu_fichier = QMenu("&Fichier", self)
        action_ouvrir = QAction("&Ouvrir un CSV…", self)
        action_ouvrir.setShortcut("Ctrl+O")
        action_ouvrir.triggered.connect(self.ouvrir_csv)
        menu_fichier.addAction(action_ouvrir)
        self.action_exporter = QAction("&Exporter le résumé mensuel…", self)
        self.action_exporter.setShortcut("Ctrl+E")
        self.action_exporter.setEnabled(False)
        self.action_exporter.triggered.connect(self.exporter_resume)
        menu_fichier.addAction(self.action_exporter)
        menu_fichier.addSeparator()
        action_quitter = QAction("&Quitter", self)
        action_quitter.setShortcut("Ctrl+Q")
        action_quitter.triggered.connect(self.close)
        menu_fichier.addAction(action_quitter)
        self.menuBar().addMenu(menu_fichier)

        # Contrôles : station, variable, mode d'affichage
        disposition_controles = QHBoxLayout()
        disposition.addLayout(disposition_controles)
        disposition_controles.addWidget(QLabel("Station :"))
        self.combo_station = QComboBox()
        disposition_controles.addWidget(self.combo_station)
        disposition_controles.addWidget(QLabel("Variable :"))
        self.combo_variable = QComboBox()
        self.combo_variable.addItems(list(VARIABLES.keys()))
        disposition_controles.addWidget(self.combo_variable)
        self.radio_quotidien = QRadioButton("Quotidien")
        self.radio_quotidien.setChecked(True)
        self.radio_mensuel = QRadioButton("Mensuel")
        self.groupe_mode = QButtonGroup(self)
        self.groupe_mode.addButton(self.radio_quotidien)
        self.groupe_mode.addButton(self.radio_mensuel)
        disposition_controles.addWidget(self.radio_quotidien)
        disposition_controles.addWidget(self.radio_mensuel)
        disposition_controles.addStretch()

        # Tout changement de contrôle met à jour les statistiques et le graphique
        self.combo_station.currentIndexChanged.connect(self.mettre_a_jour)
        self.combo_variable.currentIndexChanged.connect(self.mettre_a_jour)
        self.groupe_mode.buttonClicked.connect(self.mettre_a_jour)

        # Statistiques
        grille_stats = QGridLayout()
        disposition.addLayout(grille_stats)
        self.libelles_stats = {}
        for colonne, (cle, titre) in enumerate([("minimum", "Minimum"), ("maximum", "Maximum"),
                                                ("moyenne", "Moyenne"), ("ecart_type", "Écart-type")]):
            grille_stats.addWidget(QLabel(f"{titre} :"), 0, colonne * 2)
            libelle = QLabel("N/D")
            grille_stats.addWidget(libelle, 0, colonne * 2 + 1)
            self.libelles_stats[cle] = libelle

        # Graphique matplotlib intégré, avec sa barre d'outils
        self.figure = Figure()
        self.canevas_mpl = FigureCanvasQTAgg(self.figure)
        disposition.addWidget(NavigationToolbar2QT(self.canevas_mpl, self))
        disposition.addWidget(self.canevas_mpl)

        self.activer_controles(False)
        self.statusBar().showMessage("Ouvrez un fichier CSV (Ctrl+O)")

    def activer_controles(self, actif: bool):
        for widget in (self.combo_station, self.combo_variable, self.radio_quotidien, self.radio_mensuel):
            widget.setEnabled(actif)
        self.action_exporter.setEnabled(actif)

    def ouvrir_csv(self):
        chemin, _ = QFileDialog.getOpenFileName(self, "Ouvrir des observations", DOSSIER_DONNEES, "CSV (*.csv)")
        if not chemin:
            return
        try:
            df, nb_rejetees = charger_observations(chemin)
        except FichierObservationsInvalide as erreur:
            logger.error(f"{chemin} : {erreur}")
            QMessageBox.warning(self, "Fichier invalide", str(erreur))
            return

        self.df = df
        logger.info(f"{chemin} chargé : {len(df)} lignes, {nb_rejetees} rejetées")
        if nb_rejetees > 0:
            QMessageBox.information(self, "Lignes rejetées",
                                    f"{nb_rejetees} ligne(s) contenant des valeurs invalides ont été ignorées.")

        # blockSignals évite de redessiner une fois par station ajoutée
        self.combo_station.blockSignals(True)
        self.combo_station.clear()
        self.combo_station.addItems(sorted(df["station"].unique()))
        self.combo_station.blockSignals(False)

        self.activer_controles(True)
        self.statusBar().showMessage(f"{os.path.basename(chemin)} : {len(df)} observations")
        self.mettre_a_jour()

    def mettre_a_jour(self):
        if self.df is None:
            return
        station = self.combo_station.currentText()
        nom_variable = self.combo_variable.currentText()
        colonne, unite = VARIABLES[nom_variable]
        df_station = filtrer_station(self.df, station)

        # Statistiques calculées sur les données quotidiennes
        stats = statistiques(df_station[colonne])
        for cle, valeur in stats.items():
            self.libelles_stats[cle].setText(f"{valeur:.1f} {unite}")

        # Redessine le graphique selon le mode choisi
        self.figure.clear()
        axes = self.figure.add_subplot(111)
        if self.radio_quotidien.isChecked():
            axes.plot(df_station["date"], df_station[colonne], color="#1565c0", linewidth=1)
            axes.set_xlabel("Date")
            self.figure.autofmt_xdate()
        else:
            resume = resume_mensuel(df_station, colonne)
            etiquettes = [NOMS_MOIS[mois - 1] for mois in resume.index]
            axes.bar(etiquettes, resume.values, color="#1565c0")
            axes.set_xlabel("Mois")
            if colonne == "precipitations":
                nom_variable = "Précipitations totales"
        axes.set_title(f"{nom_variable} — {station}")
        axes.set_ylabel(unite)
        axes.grid(alpha=0.3)
        self.canevas_mpl.draw()

    def exporter_resume(self):
        chemin, _ = QFileDialog.getSaveFileName(self, "Exporter le résumé", "resume_mensuel.csv", "CSV (*.csv)")
        if not chemin:
            return
        df_station = filtrer_station(self.df, self.combo_station.currentText())
        # Un résumé mensuel par variable, réunis dans un seul DataFrame (une colonne par variable)
        resume = df_station.groupby(df_station["date"].dt.month).agg(
            temperature=("temperature", "mean"),
            precipitations=("precipitations", "sum"),
            humidite=("humidite", "mean"),
        ).round(1)
        resume.index.name = "mois"
        try:
            resume.to_csv(chemin)
        except OSError as erreur:
            QMessageBox.warning(self, "Erreur", f"Impossible d'écrire le fichier :\n{erreur}")
            return
        self.statusBar().showMessage(f"Résumé exporté : {chemin}", 3000)


if __name__ == "__main__":
    app = QApplication()
    observatoire = Observatoire()
    observatoire.show()
    app.exec()
