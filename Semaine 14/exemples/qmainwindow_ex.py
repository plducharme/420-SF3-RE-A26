from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QPushButton, QLineEdit, QFrame, QVBoxLayout, QMenu


class ExempleQMainWindow(QMainWindow):
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Exemple QMainWindow")
        
        self.widget_central = QFrame()
        self.setCentralWidget(self.widget_central)
        
        self.disposition_widget_central = QVBoxLayout()
        self.widget_central.setLayout(self.disposition_widget_central)
        
        self.label_connecte = QLabel()
        self.disposition_widget_central.addWidget(self.label_connecte)
        self.bouton = QPushButton("Pesez-moi")
        self.disposition_widget_central.addWidget(self.bouton)
        self.line_edit = QLineEdit()
        self.line_edit.textChanged.connect(self.label_connecte.setText)
        self.disposition_widget_central.addWidget(self.line_edit)
        
        # Menu à l'endroit prédéterminé du QMainWindow
        self.barre_menu = self.menuBar()
        self.menu_fichier = QMenu("Fichier")
        self.barre_menu.addMenu(self.menu_fichier)
        self.action_ouvrir = QAction("Ouvrir")
        self.action_ouvrir.triggered.connect(self.action_ouvrir_triggered)
        self.menu_fichier.addAction(self.action_ouvrir)

        # Pour créer une barre de statut à l'endroit prédéterminé par le QMainWindow
        self.barre_statut = self.statusBar()
        self.barre_statut.addPermanentWidget(QLabel("Label Permanent"))

    def action_ouvrir_triggered(self):
        self.barre_statut.showMessage("Ouverture", 8000)


app = QApplication()
qmwe = ExempleQMainWindow()
qmwe.show()
app.exec()