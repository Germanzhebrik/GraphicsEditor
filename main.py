import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QComboBox, QSpinBox,
                             QPushButton, QGraphicsView, QColorDialog,
                             QInputDialog, QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QPainter

from scene.paint_scene import PaintScene
from tools.dialogs import CoordinateDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Графический редактор")

        # Начальные настройки
        self.current_pen_color = QColor("black")
        self.current_brush_color = QColor("y-ellow")  # Было прозрачным

        self.setup_ui()

        # Таймер для корректной настройки размера сцены при старте
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.slot_timer)
        self.timer.start(100)

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # --- Левая панель инструментов ---[cite: 9]
        controls_widget = QWidget()
        side_layout = QVBoxLayout(controls_widget)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # 1. Выбор фигуры
        side_layout.addWidget(QLabel("Тип фигуры:"))
        self.shape_selector = QComboBox()
        self.shape_selector.addItem("Отрезок", PaintScene.K_LINE_TYPE)
        self.shape_selector.addItem("Ломаная", PaintScene.K_POLYLINE_TYPE)
        self.shape_selector.addItem("Эллипс", PaintScene.K_CIRCLE_TYPE)
        self.shape_selector.addItem("Прямоугольник", PaintScene.K_RECTANGLE_TYPE)
        self.shape_selector.addItem("Многоугольник", PaintScene.K_POLYGON_TYPE)
        side_layout.addWidget(self.shape_selector)

        # 2. Толщина линии
        side_layout.addWidget(QLabel("Толщина линии:"))
        self.width_spin_box = QSpinBox()
        self.width_spin_box.setRange(1, 20)
        self.width_spin_box.setValue(2)
        side_layout.addWidget(self.width_spin_box)

        # 3. Кнопки выбора цвета
        self.pen_color_btn = QPushButton("Цвет линии")
        self.update_color_button(self.pen_color_btn, self.current_pen_color)
        side_layout.addWidget(self.pen_color_btn)

        self.brush_color_btn = QPushButton("Цвет заливки")
        self.update_color_button(self.brush_color_btn, self.current_brush_color)
        side_layout.addWidget(self.brush_color_btn)

        side_layout.addSpacing(20)

        # 4. Кнопки действий
        self.btn_calculate = QPushButton("Площадь / Периметр")
        side_layout.addWidget(self.btn_calculate)

        self.btn_move = QPushButton("Переместить (X, Y)")
        side_layout.addWidget(self.btn_move)

        side_layout.addStretch()

        # --- Правая часть: Сцена ---[cite: 9]
        self.scene = PaintScene(self)
        self.scene.current_pen_color = self.current_pen_color
        self.scene.current_brush_color = self.current_brush_color
        self.scene.current_pen_width = self.width_spin_box.value()

        self.main_view = QGraphicsView(self.scene)
        self.main_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.main_view.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        main_layout.addWidget(controls_widget, 1)
        main_layout.addWidget(self.main_view, 4)

        # --- Соединение сигналов ---[cite: 9]
        self.shape_selector.currentIndexChanged.connect(self.on_shape_type_changed)
        self.pen_color_btn.clicked.connect(self.on_pen_color_clicked)
        self.brush_color_btn.clicked.connect(self.on_brush_color_clicked)
        self.width_spin_box.valueChanged.connect(self.on_pen_width_changed)
        self.btn_calculate.clicked.connect(self.on_button_calculate_clicked)
        self.btn_move.clicked.connect(self.on_button_move_clicked)

    def update_color_button(self, btn, color):
        # Визуальное отображение выбранного цвета на кнопке
        style = f"background-color: {color.name()}; border: 1px solid gray; height: 25px;"
        btn.setStyleSheet(style)

    def on_shape_type_changed(self):
        type_val = self.shape_selector.currentData()
        if type_val == PaintScene.K_POLYGON_TYPE:
            n, ok = QInputDialog.getInt(self, "Многоугольник", "Углов:", 5, 3, 50, 1)
            if ok:
                self.scene.m_vertices_count = n
        self.scene.m_type_figure = type_val

    def on_pen_color_clicked(self):
        color = QColorDialog.getColor(self.current_pen_color, self, "Цвет линии")
        if color.isValid():
            self.current_pen_color = color
            self.update_color_button(self.pen_color_btn, color)
            self.scene.current_pen_color = color
            # Если есть выделенная фигура, меняем ей цвет
            if self.scene.temp_figure:
                self.scene.temp_figure.setPenColor(color)

    def on_brush_color_clicked(self):
        color = QColorDialog.getColor(self.current_brush_color, self, "Цвет заливки")
        if color.isValid():
            self.current_brush_color = color
            self.update_color_button(self.brush_color_btn, color)
            self.scene.current_brush_color = color
            if self.scene.temp_figure:
                self.scene.temp_figure.setBrushColor(color)

    def on_pen_width_changed(self, width):
        self.scene.current_pen_width = width
        if self.scene.temp_figure:
            self.scene.temp_figure.setPenWidth(width)

    def on_button_calculate_clicked(self):
        s = self.scene.temp_figure.Area() if self.scene.temp_figure else 0
        p = self.scene.temp_figure.Perimetr() if self.scene.temp_figure else 0
        QMessageBox.information(self, "Свойства", f"Площадь: {s:.2f}\nПериметр: {p:.2f}")

    def on_button_move_clicked(self):
        dialog = CoordinateDialog(self)
        if dialog.exec():
            x = dialog.get_x()
            y = dialog.get_y()
            if self.scene.temp_figure:
                # Перемещаем фигуру на заданный вектор
                new_pos = self.scene.temp_figure.pos() + Qt.QtCore.QPointF(x, y)
                self.scene.temp_figure.setPos(new_pos)

    def slot_timer(self):
        self.timer.stop()
        # Подгоняем размер сцены под область просмотра[cite: 9]
        self.scene.setSceneRect(0, 0, self.main_view.width(), self.main_view.height())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.timer.start(100)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(1000, 700)
    window.show()
    sys.exit(app.exec())