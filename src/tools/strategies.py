from PySide6.QtCore import QPointF, QRectF
from src.logic.shapes.line import VectorLine
from src.logic.shapes.rect import VectorRect
from src.logic.shapes.ellipse import VectorEllipse

class LineStrategy:
    def create(self, scene, pos, style):
        shape = VectorLine(pos.x(), pos.y(), pos.x(), pos.y(), style=style)
        scene.addItem(shape)
        return shape

    def update(self, item, start_pos, current_pos):
        item.update_geometry(start_pos.x(), start_pos.y(), current_pos.x(), current_pos.y())


class RectStrategy:
    def create(self, scene, pos, style):
        shape = VectorLine(pos.x(), pos.y(), pos.x(), pos.y(), style=style)
        scene.addItem(shape)
        return shape

    def update(self, item, start_pos, current_pos):
        rect = QRectF(start_pos, current_pos).normalized()
        item.update_geometry(rect.x(), rect.y(), rect.width(), rect.height())


class EllipseStrategy:
    def create(self, scene, pos, style):
        shape = VectorLine(pos.x(), pos.y(), pos.x(), pos.y(), style=style)
        scene.addItem(shape)
        return shape

    def update(self, item, start_pos, current_pos):
        rect = QRectF(start_pos, current_pos).normalized()
        item.update_geometry(rect.x(), rect.y(), rect.width(), rect.height())