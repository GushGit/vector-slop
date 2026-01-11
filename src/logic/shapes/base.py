from typing import Any, List, Dict
from PySide6.QtWidgets import QGraphicsItem
from PySide6.QtGui import QPen, QColor
from src.logic.style import ShapeStyle

class VectorShape:
    """
    Mixin-класс, добавляющий векторным фигурам возможности стилизации и сериализации.
    Должен быть первым в списке наследования (MRO).
    """

    def __init__(self, style: ShapeStyle | None = None) -> None:
        """
        Инициализирует фигуру.

        Args:
            style (ShapeStyle | None): Начальный стиль. Если None, создается дефолтный.
        """
        super().__init__()
        
        self.style: ShapeStyle = style if style else ShapeStyle()
        
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        
        self._apply_style()
        
    def _apply_style(self) -> None:
        """Применяет параметры стиля (цвет, толщина) к перу QGraphicsItem."""
        if hasattr(self, 'setPen'):
            color = QColor(*self.style.color)
            pen = QPen(color)
            pen.setWidth(self.style.stroke_width)
            pen.setStyle(self.style.line_style)
            self.setPen(pen)

    def set_style(self, style: ShapeStyle) -> None:
        """
        Устанавливает новый стиль фигуры и вызывает перерисовку.

        Args:
            style (ShapeStyle): Объект нового стиля.
        """
        self.style = style
        self._apply_style()
        self.update()

    def set_color(self, color: tuple[int, int, int, int]) -> None:
        """
        Удобный метод для смены только цвета.

        Args:
            color (tuple): RGBA кортеж, например (255, 0, 0, 255).
        """
        from dataclasses import replace
        self.style = replace(self.style, color=color)
        self._apply_style()
        self.update()

    @property
    def type_name(self) -> str:
        """Возвращает строковый идентификатор типа фигуры ('rect', 'line')."""
        raise NotImplementedError

    def to_dict(self) -> Dict[str, Any]:
        """
        Сериализует состояние объекта в словарь.

        Returns:
            Dict[str, Any]: Словарь, готовый для записи в JSON.
        """
        line_style_val = self.style.line_style.value if hasattr(self.style.line_style, 'value') else int(self.style.line_style)

        return {
            "type": self.type_name,
            "data": self.get_geometry_data(),
            "style": {
                "color": self.style.color,
                "stroke_width": self.style.stroke_width,
                "line_style": line_style_val
            },
            "pos": [self.x(), self.y()]
        }

    def get_geometry_data(self) -> List[float]:
        """Возвращает список координат, специфичных для конкретной фигуры."""
        return []