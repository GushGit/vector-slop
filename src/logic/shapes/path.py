from typing import List, Dict, Any
from PySide6.QtWidgets import QGraphicsPathItem
from PySide6.QtGui import QPainterPath
from PySide6.QtCore import QPointF, QRectF
from src.logic.style import ShapeStyle
from src.constants import TYPE_PATH
from .base import VectorShape

class VectorPath(VectorShape, QGraphicsPathItem):
    """
    Фигура, представляющая произвольный путь (рисунок карандашом).
    """
    def __init__(self, points: List[tuple[float, float]] = None, style: ShapeStyle = None):
        super().__init__(style=style)
        
        self.points = []
        if points:
            for x, y in points:
                self.points.append(QPointF(x, y))
        
        self.update_path()

    def add_point(self, point: QPointF) -> None:
        self.points.append(point)
        self.update_path()

    def update_geometry(self, x: float, y: float, w: float, h: float) -> None:
        pass

    def update_path(self) -> None:
        if not self.points:
            self.setPath(QPainterPath())
            return

        path = QPainterPath()
        path.moveTo(self.points[0])
        
        for p in self.points[1:]:
            path.lineTo(p)
            
        self.setPath(path)

    def boundingRect(self) -> QRectF:
        """
        Переопределяем границы объекта.
        Добавляем запас (padding) равный половине толщины пера + 2 пикселя
        на сглаживание и пунктирные хвосты.
        """
        raw_rect = self.path().boundingRect()
        
        if self.style:
            pad = (self.style.stroke_width / 2) + 2
        else:
            pad = 2
            
        return raw_rect.adjusted(-pad, -pad, pad, pad)

    @property
    def type_name(self) -> str:
        return TYPE_PATH

    def get_geometry_data(self) -> List[tuple[float, float]]:
        return [(p.x(), p.y()) for p in self.points]