from PyQt6.QtWidgets import QGraphicsObject, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import pyqtSignal, QPointF, QRectF
from PyQt6 import QtCore
from PyQt6.QtGui import QPainter, QColor, QPen
import constants

class Figure(QGraphicsObject):
    pointChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._start_point = QPointF(0, 0)
        self._end_point = QPointF(0, 0)
        # Дефолтные цвета, чтобы фигура не была невидимой
        self.m_penColor = QColor("black")
        self.m_brushColor = QColor("yellow") 
        self.m_penWidth = 2
        self._internal_scale = 1.0
        self.pointChanged.connect(self.update)

    @QtCore.pyqtProperty(QPointF, notify=pointChanged)
    def startPoint(self): return self._start_point

    @startPoint.setter
    def startPoint(self, point: QPointF):
        if self._start_point != point:
            self.prepareGeometryChange()
            self._start_point = point
            self.pointChanged.emit()

    @QtCore.pyqtProperty(QPointF, notify=pointChanged)
    def endPoint(self): return self._end_point

    @endPoint.setter
    def endPoint(self, point: QPointF):
        if self._end_point != point:
            self.prepareGeometryChange()
            self._end_point = point
            self.pointChanged.emit()

    def setPenColor(self, color: QColor):
        self.m_penColor = color
        self.update()

    def setBrushColor(self, color: QColor):
        self.m_brushColor = color
        self.update()

    def setPenWidth(self, width: int):
        self.m_penWidth = width
        self.prepareGeometryChange()
        self.update()

    def setInternalScale(self, factor: float):
        # Защита от бесконечного увеличения/уменьшения, вызывающего краш
        new_scale = self._internal_scale * factor
        if 0.05 < new_scale < 50.0:
            self.prepareGeometryChange()
            self._internal_scale = new_scale
            self.update()

    def getInternalScale(self) -> float: return self._internal_scale
    def getCenter(self) -> QPointF: return QPointF(0, 0)

    def boundingRect(self) -> QRectF:
        # Важно: boundingRect должен покрывать всю фигуру с учетом масштаба
        rect = QRectF(self._start_point, self._end_point).normalized()
        scaled_rect = QRectF(rect.x() * self._internal_scale,
                             rect.y() * self._internal_scale,
                             rect.width() * self._internal_scale,
                             rect.height() * self._internal_scale)
        return scaled_rect.adjusted(-20, -20, 20, 20)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.save()
        painter.scale(self._internal_scale, self._internal_scale)
        self.drawShape(painter)
        painter.restore()

    def drawShape(self, painter: QPainter): raise NotImplementedError
    def Area(self) -> float: raise NotImplementedError
    def Perimetr(self) -> float: raise NotImplementedError