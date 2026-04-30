from PyQt6.QtWidgets import QGraphicsScene
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QTransform, QColor  # Добавлен QColor
import math
from tools import constants
from figures.figure import Figure
from figures.shapes import Line, Circle, Rectangle, Polyline, RegularPolygon


class PaintScene(QGraphicsScene):
    K_LINE_TYPE = 0
    K_POLYLINE_TYPE = 1
    K_CIRCLE_TYPE = 2
    K_RECTANGLE_TYPE = 3
    K_POLYGON_TYPE = 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self.temp_figure = None
        self.m_type_figure = self.K_LINE_TYPE
        self.m_vertices_count = 5

        self.current_pen_color = QColor("black")
        self.current_brush_color = QColor("yellow")
        self.current_pen_width = 2

        self.is_create_new = False
        self.is_rotate_mode = False
        self.offset = QPointF()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.is_create_new and self.m_type_figure == self.K_POLYLINE_TYPE:
                self.temp_figure.addPoint(event.scenePos())
                return

            item = self.itemAt(event.scenePos(), QTransform())
            if item and isinstance(item, Figure):
                self.temp_figure = item
                self.offset = event.scenePos() - self.temp_figure.pos()
                self.is_create_new = False
            else:
                self.createNewFigure(event.scenePos())

        elif event.button() == Qt.MouseButton.RightButton:
            item = self.itemAt(event.scenePos(), QTransform())
            if item and isinstance(item, Figure):
                self.temp_figure = item
                self.is_rotate_mode = True
                # ЖЕСТКИЙ СБРОС: исключаем конфликт состояний с созданием фигур
                self.is_create_new = False

    def createNewFigure(self, pos):
        if self.m_type_figure == self.K_LINE_TYPE:
            self.temp_figure = Line()
        elif self.m_type_figure == self.K_CIRCLE_TYPE:
            self.temp_figure = Circle()
        elif self.m_type_figure == self.K_RECTANGLE_TYPE:
            self.temp_figure = Rectangle()
        elif self.m_type_figure == self.K_POLYLINE_TYPE:
            self.temp_figure = Polyline()
        elif self.m_type_figure == self.K_POLYGON_TYPE:
            self.temp_figure = RegularPolygon(self.m_vertices_count)

        if self.temp_figure:
            self.temp_figure.setPos(pos)
            self.temp_figure.setPenColor(self.current_pen_color)
            self.temp_figure.setBrushColor(self.current_brush_color)
            self.temp_figure.setPenWidth(self.current_pen_width)
            self.addItem(self.temp_figure)
            self.is_create_new = True

    def mouseMoveEvent(self, event):
        if not self.temp_figure:
            return

        if self.is_create_new:
            local_pos = self.temp_figure.mapFromScene(event.scenePos())
            self.temp_figure.endPoint = local_pos
        elif self.is_rotate_mode:
            center = self.temp_figure.mapToScene(self.temp_figure.getCenter())
            curr_vec = event.scenePos() - center
            prev_vec = event.lastScenePos() - center

            # Защита от нулевых векторов (когда курсор стоит точно в центре фигуры)
            if curr_vec.manhattanLength() > 0 and prev_vec.manhattanLength() > 0:
                angle_rad = math.atan2(curr_vec.y(), curr_vec.x()) - math.atan2(prev_vec.y(), prev_vec.x())
                self.temp_figure.setRotation(self.temp_figure.rotation() + math.degrees(angle_rad))
        else:
            if event.buttons() & Qt.MouseButton.LeftButton:
                self.temp_figure.setPos(event.scenePos() - self.offset)

        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self.is_rotate_mode = False
        elif event.button() == Qt.MouseButton.LeftButton:
            if self.is_create_new and self.m_type_figure != self.K_POLYLINE_TYPE:
                self.is_create_new = False

    def mouseDoubleClickEvent(self, event):
        if self.is_create_new and self.m_type_figure == self.K_POLYLINE_TYPE:
            self.is_create_new = False
            self.temp_figure = None

    def wheelEvent(self, event):
        item = self.itemAt(event.scenePos(), QTransform())
        if item and isinstance(item, Figure):
            delta = event.delta()
            factor = constants.K_BIG_SCALE_NUMBER if delta > 0 else constants.K_LESS_SCALE_NUMBER
            item.setInternalScale(factor)
            event.accept()
        else:
            # Отдаем событие дальше, если крутим колесо над пустой областью
            super().wheelEvent(event)