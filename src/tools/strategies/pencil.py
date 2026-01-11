from typing import Any
from PySide6.QtCore import QPointF
from src.logic.shapes.path import VectorPath
from src.logic.style import ShapeStyle

class PencilStrategy:
    """
    Стратегия для свободного рисования (Freehand).
    """
    def create(self, scene: Any, pos: QPointF, style: ShapeStyle) -> Any:
        """
        Создает новый путь с начальной точкой.
        """
        shape = VectorPath(points=[(pos.x(), pos.y())], style=style)
        scene.addItem(shape)
        return shape

    def update(self, item: VectorPath, start_pos: QPointF, current_pos: QPointF) -> None:
        """
        Добавляет новые точки к пути при движении мыши.
        """
        item.add_point(current_pos)