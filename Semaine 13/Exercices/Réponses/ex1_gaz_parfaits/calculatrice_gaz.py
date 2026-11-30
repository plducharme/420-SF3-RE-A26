from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QApplication, QMainWindow, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                               QLineEdit, QRadioButton, QButtonGroup, QComboBox, QPushButton, QTextEdit, QMenu,
                               QMessageBox)

from gaz_parfaits import GazParfait, ValeurPhysiqueInvalide, convertir_en_kelvin, convertir_depuis_kelvin

# Feuille de style appliquée à toute la fenêtre
STYLE = """
QLabel#resultat { font-size: 16pt; font-weight: bold; color: #1b5e20; }
QLabel#erreur { color: #c62828; }
QLineEdit:disabled { background-color: #e0e0e0; }
QPushButton { padding: 6px 18px; }
"""


class CalculatriceGaz(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculatrice des gaz parfaits")
        self.setStyleSheet(STYLE)

        cadre_principal = QFrame()
        self.setCentralWidget(cadre_principal)
        disposition = QVBoxLayout()
        cadre_principal.setLayout(disposition)

        # Menus Fichier et Aide
        menu_fichier = QMenu("&Fichier", self)
        action_effacer = QAction("&Effacer l'historique", self)
        action_effacer.triggered.connect(lambda: self.historique.clear())
        menu_fichier.addAction(action_effacer)
        menu_fichier.addSeparator()
        action_quitter = QAction("&Quitter", self)
        action_quitter.setShortcut("Ctrl+Q")
        action_quitter.triggered.connect(self.close)
        menu_fichier.addAction(action_quitter)
        self.menuBar().addMenu(menu_fichier)

        menu_aide = QMenu("&Aide", self)
        action_a_propos = QAction("À &propos", self)
        action_a_propos.triggered.connect(
            lambda: QMessageBox.about(self, "À propos", "Loi des gaz parfaits : PV = nRT\nR = 8,314 kPa·L/(mol·K)"))
        menu_aide.addAction(action_a_propos)
        self.menuBar().addMenu(menu_aide)

        # Consigne
        disposition.addWidget(QLabel("Cochez la grandeur à calculer, puis entrez les trois autres :"))

        # Grille : bouton radio | champ de saisie | unité
        grille = QGridLayout()
        disposition.addLayout(grille)
        self.groupe_inconnue = QButtonGroup(self)
        self.champs = {}
        grandeurs = [("pression", "Pression"), ("volume", "Volume"),
                     ("temperature", "Température"), ("moles", "Quantité de gaz")]
        unites = {"pression": "kPa", "volume": "L", "moles": "mol"}
        # Garde l'ordre des clés pour retrouver la grandeur à partir de l'identifiant du bouton radio
        self.cles = []
        for ligne, (cle, libelle) in enumerate(grandeurs):
            bouton_radio = QRadioButton(libelle)
            self.groupe_inconnue.addButton(bouton_radio, ligne)
            grille.addWidget(bouton_radio, ligne, 0)

            champ = QLineEdit()
            champ.setPlaceholderText("valeur")
            # Entrée dans un champ déclenche aussi le calcul
            champ.returnPressed.connect(self.calculer)
            grille.addWidget(champ, ligne, 1)
            self.champs[cle] = champ
            self.cles.append(cle)

            # La température a une liste déroulante d'unités, les autres un simple libellé
            if cle == "temperature":
                self.unite_temperature = QComboBox()
                self.unite_temperature.addItems(["K", "°C", "°F"])
                grille.addWidget(self.unite_temperature, ligne, 2)
            else:
                grille.addWidget(QLabel(unites[cle]), ligne, 2)

        self.groupe_inconnue.idClicked.connect(self.inconnue_changee)
        # Le volume est l'inconnue par défaut
        self.groupe_inconnue.button(1).setChecked(True)
        self.inconnue_changee(1)

        # Bouton de calcul
        disposition_bouton = QHBoxLayout()
        disposition_bouton.addStretch()
        self.bouton_calculer = QPushButton("Calculer")
        self.bouton_calculer.clicked.connect(self.calculer)
        disposition_bouton.addWidget(self.bouton_calculer)
        disposition.addLayout(disposition_bouton)

        # Résultat et message d'erreur (caché par défaut)
        self.libelle_resultat = QLabel("—")
        self.libelle_resultat.setObjectName("resultat")
        disposition.addWidget(self.libelle_resultat)
        self.libelle_erreur = QLabel()
        self.libelle_erreur.setObjectName("erreur")
        self.libelle_erreur.hide()
        disposition.addWidget(self.libelle_erreur)

        # Historique des calculs (lecture seule)
        disposition.addWidget(QLabel("Historique :"))
        self.historique = QTextEdit()
        self.historique.setReadOnly(True)
        disposition.addWidget(self.historique)

        self.statusBar().showMessage("Prêt")

    def inconnue_changee(self, identifiant: int):
        # Désactive et vide le champ de l'inconnue; active les trois autres
        for index, cle in enumerate(self.cles):
            est_inconnue = index == identifiant
            self.champs[cle].setEnabled(not est_inconnue)
            if est_inconnue:
                self.champs[cle].clear()

    def lire_valeur(self, cle: str) -> float:
        # Accepte la virgule comme séparateur décimal; float() lève ValueError si le texte n'est pas un nombre
        texte = self.champs[cle].text().strip().replace(",", ".")
        valeur = float(texte)
        if cle == "temperature":
            valeur = convertir_en_kelvin(valeur, self.unite_temperature.currentText())
        return valeur

    def calculer(self):
        self.libelle_erreur.hide()
        inconnue = self.cles[self.groupe_inconnue.checkedId()]

        try:
            # Lit les trois valeurs connues; l'inconnue reste à None
            valeurs = {}
            for cle in self.cles:
                if cle != inconnue:
                    valeurs[cle] = self.lire_valeur(cle)
            gaz = GazParfait(valeurs.get("pression"), valeurs.get("volume"),
                             valeurs.get("temperature"), valeurs.get("moles"))
            resultat = gaz.calculer(inconnue)
        except ValueError:
            # Erreur de saisie : message discret sous le résultat
            self.libelle_erreur.setText("Entrez des nombres valides dans les trois champs (ex. : 101,3).")
            self.libelle_erreur.show()
            self.statusBar().showMessage("Saisie invalide")
            return
        except ValeurPhysiqueInvalide as erreur:
            # Erreur physique : boîte de dialogue d'avertissement
            QMessageBox.warning(self, "Valeur invalide", str(erreur))
            self.statusBar().showMessage("Valeur physiquement invalide")
            return

        # Affiche la température dans l'unité choisie, les autres grandeurs dans leur unité fixe
        if inconnue == "temperature":
            unite = self.unite_temperature.currentText()
            valeur_affichee = convertir_depuis_kelvin(resultat, unite)
            texte = f"T = {valeur_affichee:.2f} {unite} ({resultat:.2f} K)"
        else:
            symboles = {"pression": ("P", "kPa"), "volume": ("V", "L"), "moles": ("n", "mol")}
            symbole, unite = symboles[inconnue]
            valeur_affichee = resultat
            texte = f"{symbole} = {resultat:.3f} {unite}"

        self.champs[inconnue].setText(f"{valeur_affichee:.3f}")
        self.libelle_resultat.setText(texte)
        self.historique.append(texte)
        self.statusBar().showMessage("Calcul effectué", 3000)


if __name__ == "__main__":
    app = QApplication()
    calculatrice = CalculatriceGaz()
    calculatrice.show()
    app.exec()
