from PySide6.QtWidgets import QApplication, QFrame, QGridLayout, QLabel
from PySide6.QtCore import Qt


class GridLayoutExemple(QFrame):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Exemple GridLayout")
        self.disposition_grille = QGridLayout()
        self.setLayout(self.disposition_grille)

        self.label_0_0 = QLabel("Je suis en 0,0")
        self.label_0_0.setFrameShape(QFrame.Shape.Box)
        self.label_0_0.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.disposition_grille.addWidget(self.label_0_0, 0, 0, 1, 1)
        self.label_1_1_1_2 = QLabel("Label en 1, 1 sur 2 colonnes")
        self.label_1_1_1_2.setFrameShape(QFrame.Shape.Box)
        self.label_1_1_1_2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.disposition_grille.addWidget(self.label_1_1_1_2, 1, 1, 1, 2)
        self.label_1_0_2_1 = QLabel("Label en 1, 0 sur 2 lignes")
        self.label_1_0_2_1.setFrameShape(QFrame.Shape.Box)
        self.label_1_0_2_1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.disposition_grille.addWidget(self.label_1_0_2_1, 1, 0, 2, 1)
        self.label_3_0_2_2 = QLabel("label en 2, 0 sur 2 lignes 2 cols")
        self.label_3_0_2_2.setFrameShape(QFrame.Shape.Box)
        self.label_3_0_2_2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.disposition_grille.addWidget(self.label_3_0_2_2, 3, 0, 2, 2)




app = QApplication()
gle = GridLayoutExemple()
gle.show()
app.exec()
