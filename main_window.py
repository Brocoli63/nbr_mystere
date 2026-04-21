"""
# =====================================================
# Fichier: Sommatif02Final2
# Créé: 2026-03-02 11:02
# Auteur: sylvain.branconnier (Montréal, QC)
# Projet: Sommatif02
# Version: 1.0 - PySide6 Native Apps
# =====================================================

# Objectif: Chargement QSS 1 seul fichier externe + switch dark/light
"""

import sys
import random

from PySide6.QtCore import Slot
from PySide6.QtGui import QIcon, QAction
from PySide6.QtWidgets import QMainWindow, QToolBar, QStatusBar, QWidget, QVBoxLayout, QHBoxLayout, QCheckBox, QLabel, \
    QPushButton, QLCDNumber, QProgressBar, QMessageBox, QApplication, QLineEdit


def charger_qss(mode):
    """Charge le fichier QSS ou retourne vide si absent"""
    try:
        with open(f"{mode}.qss", 'r') as f:
            return f.read()
    except:
        return ""


class FenetreNbrMystere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.nombre_mystere = random.randint(1, 100)
        self.essais = 0
        self.mode_sombre = False  # État initial : light

        self.setWindowTitle("Sommatif2 - Trouver le nombre mystère")
        self.setWindowIcon(QIcon("icons/nbrmystere.png"))
        self.resize(600, 400)

        # Menu et toolbar
        act_init = QAction(QIcon("icons/init.png"), "&Initialiser jeu", self)
        act_init.setStatusTip("Initialiser le jeu")
        act_init.triggered.connect(self.initialiser_jeu)
        act_trump = QAction(QIcon("icons/trump.png"), "Désorganiser jeu", self)
        act_trump.setStatusTip("Désorganiser le jeu")
        act_trump.triggered.connect(self.desorganise_jeu)

        menu_bar = self.menuBar()
        jeu_menu = menu_bar.addMenu("&Jeu")
        jeu_menu.addAction(act_init)
        jeu_menu.addSeparator()
        jeu_menu.addAction(act_trump)

        toolbar = QToolBar("Je suis une barre d'outils")
        self.addToolBar(toolbar)
        toolbar.addAction(act_init)
        toolbar.addAction(act_trump)

        my_statusbar: QStatusBar = self.statusBar()
        my_statusbar.showMessage(self.windowTitle())

        # Zone centrale
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(40, 20, 40, 20)

        #  ===== Switch mode Sombre / Light =====
        hbox_dark = QHBoxLayout()
        self.chk_dark = QCheckBox("Activer Mode Sombre")
        # Signal pour QCheckBox
        self.chk_dark.toggled.connect(self.appliquer_mode_sombre)
        hbox_dark.addWidget(self.chk_dark)
        hbox_dark.addStretch()
        main_layout.addLayout(hbox_dark)
        self.chk_dark.setStatusTip(f"Activer mode sombre")

        # Instructions
        self.lbl_instruct = QLabel("Devinez le nombre mystère entre 1 et 100.")
        main_layout.addWidget(self.lbl_instruct)

        # Label + champ saisie + bouton
        hbox1_layout = QHBoxLayout()
        hbox1_layout.setSpacing(50)
        self.lbl_proposition = QLabel("Entrez votre proposition :")
        hbox1_layout.addWidget(self.lbl_proposition)

        self.le_proposition = QLineEdit()
        self.le_proposition.setFixedWidth(100)
        hbox1_layout.addWidget(self.le_proposition)

        self.btn_deviner = QPushButton("Deviner")
        hbox1_layout.addWidget(self.btn_deviner)
        self.btn_deviner.clicked.connect(self.verifier_proposition)
        hbox1_layout.addStretch()
        main_layout.addLayout(hbox1_layout)

        # Feedback
        hbox2_layout = QHBoxLayout()
        self.lbl_feedback = QLabel("")
        hbox2_layout.addWidget(self.lbl_feedback)
        main_layout.addLayout(hbox2_layout)

        # Compteur essais
        hbox3_layout = QHBoxLayout()
        hbox3_layout.addStretch(2)
        vbox_layout = QVBoxLayout()
        self.lbl_lcd = QLabel("Nombre d'essais")
        vbox_layout.addWidget(self.lbl_lcd)
        self.lcd_essais = QLCDNumber()
        self.lcd_essais.setFixedHeight(100)
        self.lcd_essais.setFixedWidth(200)
        vbox_layout.addWidget(self.lcd_essais)
        hbox3_layout.addLayout(vbox_layout)
        self.lcd_essais.display(0)
        main_layout.addLayout(hbox3_layout)

        # Barre de progression
        self.prg_essais = QProgressBar()
        self.prg_essais.setMaximumHeight(20)
        self.prg_essais.setValue(0)
        my_statusbar.addPermanentWidget(self.prg_essais)

        # Charger le style light au démarrage
        self.setStyleSheet(charger_qss("qss/light"))

    @Slot()
    def appliquer_mode_sombre(self, checked):
        """Toggle colère avec CONFIRMATION"""
        if checked:
            # Confirmer avant d'appliquer le thème sombre
            reponse = QMessageBox.question(
                self,
                "Mode Sombre",
                "Voulez-vous appliquer le mode sombre ?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No  # Par défaut = Non
            )

            if reponse == QMessageBox.Yes:
                self.chk_dark.setText("Activer Mode Sombre")
                self.setStyleSheet(charger_qss("qss/dark"))
                self.statusBar().showMessage("Mode sombre activé !")
            else:
                # Utilisateur refuse → décocher
                self.chk_dark.setChecked(False)
                return

        else:
            # Thème light
            self.chk_dark.setText("Activer Mode Sombre")
            self.setStyleSheet(charger_qss("qss/light"))
            self.statusBar().showMessage("Mode normal")

    @Slot()
    def verifier_proposition(self):
        try:
            proposition = int(self.le_proposition.text())
            self.essais += 1
            self.lcd_essais.display(self.essais)
            self.prg_essais.setValue(self.essais)
            self.lcd_essais.setStatusTip(f"Nombre d'essais: {self.essais}")

            if proposition < self.nombre_mystere:
                self.lbl_feedback.setText(f"C'est plus grand que {proposition}.")
            elif proposition > self.nombre_mystere:
                self.lbl_feedback.setText(f"C'est plus petit que {proposition}.")
            else:
                message = f"Bravo ! Vous avez trouvé le nombre mystère en {self.essais} essais."
                self.lbl_feedback.setText(message)
        except ValueError:
            self.lbl_feedback.setText("Veuillez entrer un nombre entier valide.")

    @Slot()
    def initialiser_jeu(self):
        self.nombre_mystere = random.randint(1, 100)
        self.essais = 0
        self.prg_essais.setValue(self.essais)
        self.le_proposition.setText("")
        self.lcd_essais.display(self.essais)
        self.lbl_feedback.setText("")

    @Slot()
    def desorganise_jeu(self):
        # Confirmation avant destruction
        reponse = QMessageBox.question(
            self,
            "Confirmation",
            "Donald va bousiller votre partie ! Êtes-vous sûr ?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No  # Bouton par défaut
        )

        if reponse == QMessageBox.Yes:
            self.essais += 30
            self.prg_essais.setValue(self.essais)
            self.le_proposition.setText("")
            self.lcd_essais.display(self.essais)
            self.lbl_feedback.setText("Je m'appelle Donald et j'ai bousillé votre partie")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    fenetre = FenetreNbrMystere()
    fenetre.show()
    sys.exit(app.exec())
