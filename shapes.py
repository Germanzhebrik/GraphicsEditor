# shapes.py
import math
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QPainterPath, QPainterPathStroker
from PyQt6.QtGui import QVector2D
from figure import Figure
import constants

class Circle(Figure):
    def copy(self) -> Figure:
        new_figure = Circle()
        new_figure.startPoint = self.startPoint
        new_figure.endPoint = self.endPoint
        new_figure.setPenColor(self.m_penColor)
        new_figure.setBrushColor(self.m_brushColor)
        new_figure.setPenWidth(self.m_penWidth)
        new_figure.setPos(self.pos())
        new_figure.setRotation(self.rotation())
        new_figure.setInternalScale(self.getInternalScale())
        return new_figure

    def boundingRect(self) -> QRectF:
        rx = abs(self.endPoint.x()) * self._internal_scale
        ry = abs(self.endPoint.y()) * self._internal_scale
        return QRectF(-rx, -ry, 2 * rx, 2 * ry).adjusted(
            -constants.K_EXPAND_SIZE, -constants.K_EXPAND_SIZE,
            constants.K_EXPAND_SIZE, constants.K_EXPAND_SIZE
        )

    def drawShape(self, painter: QPainter):
        painter.setPen(QPen(self.m_penColor, self.m_penWidth))
        painter.setBrush(self.m_brushColor)
        rx = abs(self.endPoint.x())
        ry = abs(self.endPoint.y())
        painter.drawEllipse(QPointF(0, 0), rx, ry)

    def Area(self) -> float:
        rx = abs(self.endPoint.x()) * self._internal_scale
        ry = abs(self.endPoint.y()) * self._internal_scale
        return math.pi * rx * ry

    def Perimetr(self) -> float:
        a = abs(self.endPoint.x()) * self._internal_scale
        b = abs(self.endPoint.y()) * self._internal_scale
        if a + b == 0:
            return 0.0
        h = ((a - b) ** 2) / ((a + b) ** 2)
        return math.pi * (a + b) * (1 + (3 * h) / (10 + math.sqrt(4 - 3 * h)))


class Rectangle(Figure):
    def copy(self) -> Figure:
        new_figure = Rectangle()
        new_figure.startPoint = self.startPoint
        new_figure.endPoint = self.endPoint
        new_figure.setPenColor(self.m_penColor)
        new_figure.setBrushColor(self.m_brushColor)
        new_figure.setPenWidth(self.m_penWidth)
        new_figure.setPos(self.pos())
        new_figure.setRotation(self.rotation())
        new_figure.setInternalScale(self.getInternalScale())
        return new_figure

    def boundingRect(self) -> QRectF:
        w = abs(self.endPoint.x()) * 2 * self._internal_scale
        h = abs(self.endPoint.y()) * 2 * self._internal_scale
        return QRectF(-w / 2, -h / 2, w, h).adjusted(
            -constants.K_EXPAND_SIZE, -constants.K_EXPAND_SIZE,
            constants.K_EXPAND_SIZE, constants.K_EXPAND_SIZE
        )

    def drawShape(self, painter: QPainter):
        painter.setPen(QPen(self.m_penColor, self.m_penWidth))
        painter.setBrush(self.m_brushColor)
        w = abs(self.endPoint.x()) * 2
        h = abs(self.endPoint.y()) * 2
        painter.drawRect(QRectF(-w / 2, -h / 2, w, h))

    def Area(self) -> float:
        w = abs(self.endPoint.x()) * 2 * self._internal_scale
        h = abs(self.endPoint.y()) * 2 * self._internal_scale
        return w * h

    def Perimetr(self) -> float:
        w = abs(self.endPoint.x()) * 2 * self._internal_scale
        h = abs(self.endPoint.y()) * 2 * self._internal_scale
        return (w + h) * 2


class Line(Figure):
    def copy(self) -> Figure:
        new_figure = Line()
        new_figure.startPoint = self.startPoint
        new_figure.endPoint = self.endPoint
        new_figure.setPenColor(self.m_penColor)
        new_figure.setBrushColor(self.m_brushColor)
        new_figure.setPenWidth(self.m_penWidth)
        new_figure.setPos(self.pos())
        new_figure.setRotation(self.rotation())
        new_figure.setInternalScale(self.getInternalScale())
        return new_figure

    def drawShape(self, painter: QPainter):
        painter.setPen(QPen(self.m_penColor, self.m_penWidth))
        painter.drawLine(QPointF(0, 0), self.endPoint)

    def Area(self) -> float:
        return 0.0
    def Perimetr(self) -> float:
        # Длина отрезка через гипотенузу[cite: 7]
        return math.sqrt(self.endPoint.x() ** 2 + self.endPoint.y() ** 2) * self._internal_scale


class Polyline(Figure):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.m_points = [QPointF(0, 0)]

    def addPoint(self, scene_pos: QPointF):
        local_pos = self.mapFromScene(scene_pos)
        self.m_points.append(local_pos)
        self.endPoint = local_pos
        self.prepareGeometryChange()
        self.update()

    def boundingRect(self) -> QRectF:
        # Учитываем все точки для корректного обновления экрана
        pts = self.m_points + [self.endPoint]
        xs = [p.x() for p in pts]
        ys = [p.y() for p in pts]
        rect = QRectF(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
        return rect.adjusted(-10, -10, 10, 10)

    def drawShape(self, painter: QPainter):
        painter.setPen(QPen(self.m_penColor, self.m_penWidth))
        if not self.m_points: return

        from PyQt6.QtGui import QPainterPath
        path = QPainterPath()
        path.moveTo(self.m_points[0])
        for pt in self.m_points[1:]:
            path.lineTo(pt)
        path.lineTo(self.endPoint)  # Хвост за мышкой
        painter.drawPath(path)

    def Area(self) -> float:
        return 0.0

    def Perimetr(self) -> float:
        p = 0.0
        for i in range(len(self.m_points) - 1):
            p += (self.m_points[i + 1] - self.m_points[i]).manhattanLength()
        p += (self.endPoint - self.m_points[-1]).manhattanLength()
        return p * self._internal_scale


class RegularPolygon(Figure):
    def __init__(self, vertices=5, parent=None):
        super().__init__(parent)
        self.vertices = vertices

    def drawShape(self, painter: QPainter):
        painter.setPen(QPen(self.m_penColor, self.m_penWidth))
        painter.setBrush(self.m_brushColor)

        radius = max(abs(self.endPoint.x()), abs(self.endPoint.y()))
        from PyQt6.QtGui import QPolygonF
        polygon = QPolygonF()

        for i in range(self.vertices):
            angle = -math.pi / 2 + (2.0 * math.pi * i / self.vertices)
            polygon.append(QPointF(radius * math.cos(angle), radius * math.sin(angle)))

        painter.drawPolygon(polygon)

    def Area(self) -> float:
        radius = max(abs(self.endPoint.x()), abs(self.endPoint.y())) * self._internal_scale
        return (self.vertices * (radius ** 2) * math.sin(2 * math.pi / self.vertices)) / 2

    def Perimetr(self) -> float:
        radius = max(abs(self.endPoint.x()), abs(self.endPoint.y())) * self._internal_scale
        side = 2 * radius * math.sin(math.pi / self.vertices)
        return self.vertices * side