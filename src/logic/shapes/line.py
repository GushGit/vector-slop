from PySide6.QtWidgets import QGraphicsPathItem
from PySide6.QtGui import QPainterPath
from src.logic.style import ShapeStyle
from .base import VectorShape

class VectorLine(VectorShape, QGraphicsPathItem):
    def __init__(self, x1=0, y1=0, x2=0, y2=0, style: ShapeStyle = None):
        super().__init__(style=style)
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.update_path()

    def update_geometry(self, x1, y1, x2, y2):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.update_path()

    def update_path(self):
        path = QPainterPath()
        path.moveTo(self.x1, self.y1)
        path.lineTo(self.x2, self.y2)
        self.setPath(path)

    @property
    def type_name(self) -> str:
        return "line"

    def get_geometry_data(self) -> list:
        return [self.x1, self.y1, self.x2, self.y2]