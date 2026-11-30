import json
import math

import numpy as np
from PySide6.QtCore import Qt, Signal, QPointF
from PySide6.QtGui import QAction, QPixmap, QPainter, QColor, QPen, QBrush, QMouseEvent, QKeyEvent
from PySide6.QtWidgets import (QApplication, QMainWindow, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSlider,
                               QPushButton, QColorDialog, QFileDialog, QMenu, QMessageBox)

LARGEUR = 700
HAUTEUR = 450
COULEUR_FOND = "#0b1026"
# Distance maximale (en pixels) pour qu'un clic droit retire une étoile
DISTANCE_SUPPRESSION = 15


class CanevasCiel(QLabel):
    # Signal personnalisé émis chaque fois que le nombre d'étoiles change
    nb_etoiles_change = Signal(int)

    def __init__(self):
        super().__init__()
        # Taille fixe : les coordonnées de la souris correspondent alors exactement à celles du pixmap
        self.setFixedSize(LARGEUR, HAUTEUR)

        self.etoiles: list[QPointF] = []
        self.taille_etoile = 8
        self.couleur_lignes = QColor("#7fb3ff")

        # Extra : 150 petites étoiles de fond générées une seule fois avec numpy
        generateur = np.random.default_rng()
        self.fond_x = generateur.integers(0, LARGEUR, 150)
        self.fond_y = generateur.integers(0, HAUTEUR, 150)

        self.pixmap_ciel = QPixmap(LARGEUR, HAUTEUR)
        self.redessiner()

    def redessiner(self):
        # Repart d'un ciel vide, puis dessine le fond, les lignes et les étoiles
        self.pixmap_ciel.fill(QColor(COULEUR_FOND))
        peintre = QPainter(self.pixmap_ciel)
        peintre.setRenderHint(QPainter.RenderHint.Antialiasing)

        peintre.setPen(QPen(QColor("#6a6f8c"), 1))
        for x, y in zip(self.fond_x, self.fond_y):
            peintre.drawPoint(int(x), int(y))

        # Relie chaque étoile à la précédente
        peintre.setPen(QPen(self.couleur_lignes, 2, Qt.PenStyle.DashLine))
        for i in range(1, len(self.etoiles)):
            peintre.drawLine(self.etoiles[i - 1], self.etoiles[i])

        # Les étoiles sont des disques blancs sans contour
        peintre.setPen(Qt.PenStyle.NoPen)
        peintre.setBrush(QBrush(QColor("white")))
        rayon = self.taille_etoile / 2
        for etoile in self.etoiles:
            peintre.drawEllipse(etoile, rayon, rayon)

        # Le peintre doit être terminé avant d'afficher le pixmap
        peintre.end()
        self.setPixmap(self.pixmap_ciel)
        self.nb_etoiles_change.emit(len(self.etoiles))

    def mousePressEvent(self, event: QMouseEvent, /):
        position = event.position()
        if event.button() == Qt.MouseButton.LeftButton:
            self.etoiles.append(position)
            self.redessiner()
        elif event.button() == Qt.MouseButton.RightButton:
            self.retirer_plus_proche(position)
        else:
            super().mousePressEvent(event)

    def retirer_plus_proche(self, position: QPointF):
        # Cherche l'étoile la plus proche du clic
        index_proche = None
        distance_min = DISTANCE_SUPPRESSION
        for index, etoile in enumerate(self.etoiles):
            distance = math.hypot(etoile.x() - position.x(), etoile.y() - position.y())
            if distance <= distance_min:
                distance_min = distance
                index_proche = index
        if index_proche is not None:
            self.etoiles.pop(index_proche)
            self.redessiner()

    def annuler_derniere(self):
        if self.etoiles:
            self.etoiles.pop()
            self.redessiner()

    def effacer(self):
        self.etoiles.clear()
        self.redessiner()

    def changer_taille(self, taille: int):
        self.taille_etoile = taille
        self.redessiner()

    def changer_couleur(self, couleur: QColor):
        self.couleur_lignes = couleur
        self.redessiner()


class CarteDuCiel(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Carte du ciel")

        cadre = QFrame()
        self.setCentralWidget(cadre)
        disposition = QVBoxLayout()
        cadre.setLayout(disposition)

        self.canevas = CanevasCiel()
        disposition.addWidget(self.canevas)

        # Barre de contrôles sous le canevas
        disposition_controles = QHBoxLayout()
        disposition.addLayout(disposition_controles)
        disposition_controles.addWidget(QLabel("Taille des étoiles :"))
        self.curseur_taille = QSlider(Qt.Orientation.Horizontal)
        self.curseur_taille.setRange(2, 20)
        self.curseur_taille.setValue(self.canevas.taille_etoile)
        self.curseur_taille.valueChanged.connect(self.canevas.changer_taille)
        disposition_controles.addWidget(self.curseur_taille)

        self.bouton_couleur = QPushButton("Couleur des lignes…")
        self.bouton_couleur.clicked.connect(self.choisir_couleur)
        disposition_controles.addWidget(self.bouton_couleur)

        self.bouton_effacer = QPushButton("Effacer")
        self.bouton_effacer.clicked.connect(self.canevas.effacer)
        disposition_controles.addWidget(self.bouton_effacer)

        self.libelle_compteur = QLabel("Étoiles : 0")
        disposition_controles.addWidget(self.libelle_compteur)

        # Le signal personnalisé met à jour le compteur et la barre d'état
        self.canevas.nb_etoiles_change.connect(self.nb_etoiles_change)

        # Menu Fichier
        menu_fichier = QMenu("&Fichier", self)
        action_nouveau = QAction("&Nouveau", self)
        action_nouveau.setShortcut("Ctrl+N")
        action_nouveau.triggered.connect(self.canevas.effacer)
        menu_fichier.addAction(action_nouveau)
        action_ouvrir = QAction("&Ouvrir une constellation…", self)
        action_ouvrir.setShortcut("Ctrl+O")
        action_ouvrir.triggered.connect(self.ouvrir_constellation)
        menu_fichier.addAction(action_ouvrir)
        action_sauver_json = QAction("Enregistrer la &constellation…", self)
        action_sauver_json.setShortcut("Ctrl+Shift+S")
        action_sauver_json.triggered.connect(self.enregistrer_constellation)
        menu_fichier.addAction(action_sauver_json)
        action_sauver_image = QAction("Enregistrer l'&image…", self)
        action_sauver_image.setShortcut("Ctrl+S")
        action_sauver_image.triggered.connect(self.enregistrer_image)
        menu_fichier.addAction(action_sauver_image)
        menu_fichier.addSeparator()
        action_quitter = QAction("&Quitter", self)
        action_quitter.setShortcut("Ctrl+Q")
        action_quitter.triggered.connect(self.close)
        menu_fichier.addAction(action_quitter)
        self.menuBar().addMenu(menu_fichier)

        self.statusBar().showMessage("Clic gauche : ajouter une étoile | Clic droit : retirer | Ctrl+Z : annuler")

    def nb_etoiles_change(self, nombre: int):
        self.libelle_compteur.setText(f"Étoiles : {nombre}")

    def keyPressEvent(self, event: QKeyEvent, /):
        # Ctrl+Z retire la dernière étoile ajoutée
        if event.key() == Qt.Key.Key_Z and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self.canevas.annuler_derniere()
        else:
            super().keyPressEvent(event)

    def choisir_couleur(self):
        couleur = QColorDialog.getColor(self.canevas.couleur_lignes, self, "Couleur des lignes")
        # isValid() est faux si l'utilisateur a annulé
        if couleur.isValid():
            self.canevas.changer_couleur(couleur)

    def enregistrer_image(self):
        chemin, _ = QFileDialog.getSaveFileName(self, "Enregistrer l'image", "constellation.png", "Images (*.png)")
        if chemin:
            if self.canevas.pixmap_ciel.save(chemin):
                self.statusBar().showMessage(f"Image enregistrée : {chemin}", 3000)
            else:
                QMessageBox.warning(self, "Erreur", "Impossible d'enregistrer l'image.")

    def enregistrer_constellation(self):
        chemin, _ = QFileDialog.getSaveFileName(self, "Enregistrer la constellation", "constellation.json",
                                                "JSON (*.json)")
        if not chemin:
            return
        # Les QPointF ne sont pas sérialisables : on les convertit en listes [x, y]
        points = [[etoile.x(), etoile.y()] for etoile in self.canevas.etoiles]
        try:
            with open(chemin, "w", encoding="utf8") as fichier:
                json.dump({"etoiles": points}, fichier, indent=2)
        except OSError as erreur:
            QMessageBox.warning(self, "Erreur", f"Impossible d'écrire le fichier :\n{erreur}")
            return
        self.statusBar().showMessage(f"Constellation enregistrée : {chemin}", 3000)

    def ouvrir_constellation(self):
        chemin, _ = QFileDialog.getOpenFileName(self, "Ouvrir une constellation", ".", "JSON (*.json)")
        if not chemin:
            return
        try:
            with open(chemin, encoding="utf8") as fichier:
                donnees = json.load(fichier)
            etoiles = [QPointF(float(x), float(y)) for x, y in donnees["etoiles"]]
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as erreur:
            QMessageBox.warning(self, "Fichier invalide", f"Impossible de lire la constellation :\n{erreur}")
            return
        self.canevas.etoiles = etoiles
        self.canevas.redessiner()


if __name__ == "__main__":
    app = QApplication()
    carte = CarteDuCiel()
    carte.show()
    app.exec()
