# dialogs.py
from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtGui import QDoubleValidator

class CoordinateDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Введите координаты")

        self.x_edit = QLineEdit(self)
        self.y_edit = QLineEdit(self)

        # Валидация только чисел[cite: 3]
        self.x_edit.setValidator(QDoubleValidator(self))
        self.y_edit.setValidator(QDoubleValidator(self))

        ok_button = QPushButton("Ok", self)
        cancel_button = QPushButton("Cancel", self)

        ok_button.clicked.connect(self.accept_input)
        cancel_button.clicked.connect(self.reject)

        x_layout = QHBoxLayout()
        x_layout.addWidget(QLabel("x:"))
        x_layout.addWidget(self.x_edit)

        y_layout = QHBoxLayout()
        y_layout.addWidget(QLabel("y:"))
        y_layout.addWidget(self.y_edit)

        main_layout = QVBoxLayout(self)
        main_layout.addLayout(x_layout)
        main_layout.addLayout(y_layout)
        main_layout.addWidget(ok_button)
        main_layout.addWidget(cancel_button)

    def accept_input(self):
        try:
            float(self.x_edit.text())
            float(self.y_edit.text())
            self.accept()
        except ValueError:
            pass

    def get_x(self) -> float:
        return float(self.x_edit.text() or 0)

    def get_y(self) -> float:
        return float(self.y_edit.text() or 0)