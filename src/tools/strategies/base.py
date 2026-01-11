from typing import Protocol, Any
from PySide6.QtCore import QPointF
from src.logic.style import ShapeStyle

class ShapeStrategy(Protocol):
    """
    Интерфейс стратегии.
    Любая стратегия должна уметь создавать фигуру и обновлять её при движении мыши.
    """
    def create(self, scene, pos: QPointF, style: ShapeStyle) -> Any:
        ...
        
    def update(self, item: Any, start_pos: QPointF, current_pos: QPointF) -> None:
        ...