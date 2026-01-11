from typing import Dict, Any, Optional, Callable
from PySide6.QtCore import Qt

from src.logic.shapes import VectorRect, VectorLine, VectorEllipse, VectorGroup, VectorPath
from src.logic.style import ShapeStyle
from src.logic.shapes.base import VectorShape
from src.constants import TYPE_RECT, TYPE_LINE, TYPE_ELLIPSE, TYPE_GROUP, TYPE_PATH

class ShapeFactory:
    """
    Фабрика для восстановления объектов.
    Использует словарь (Registry) вместо if-else для выбора алгоритма создания.
    """

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> Optional[VectorShape]:
        """
        Главный метод восстановления.
        """
        shape_type = data.get("type")
        
        style_data = data.get("style", {})
        style = ShapeStyle(
            color=tuple(style_data.get("color", (0, 0, 0, 255))),
            stroke_width=style_data.get("stroke_width", 2),
            line_style=Qt.PenStyle(style_data.get("line_style", 1))
        )

        creator_func = ShapeFactory._get_creator(shape_type)
        if not creator_func:
            return None

        item = creator_func(data, style)

        if item:
            pos = data.get("pos", [0, 0])
            item.setPos(pos[0], pos[1])

        return item

    @staticmethod
    def _create_rect(data: dict, style: ShapeStyle) -> Optional[VectorShape]:
        coords = data.get("data", [])
        if len(coords) == 4:
            return VectorRect(*coords, style=style)
        return None

    @staticmethod
    def _create_line(data: dict, style: ShapeStyle) -> Optional[VectorShape]:
        coords = data.get("data", [])
        if len(coords) == 4:
            return VectorLine(*coords, style=style)
        return None

    @staticmethod
    def _create_ellipse(data: dict, style: ShapeStyle) -> Optional[VectorShape]:
        coords = data.get("data", [])
        if len(coords) == 4:
            return VectorEllipse(*coords, style=style)
        return None

    @staticmethod
    def _create_path(data: dict, style: ShapeStyle) -> Optional[VectorShape]:
        points = data.get("data", [])
        return VectorPath(points=points, style=style)

    @staticmethod
    def _create_group(data: dict, style: ShapeStyle) -> Optional[VectorShape]:
        group = VectorGroup(style=style)
        children_data = data.get("children", [])
        
        for child_data in children_data:
            child_item = ShapeFactory.from_dict(child_data)
            
            if child_item:
                group.addToGroup(child_item)
                child_pos = child_data.get("pos", [0, 0])
                child_item.setPos(*child_pos)
        
        return group

    _CREATORS: Dict[str, Callable] = {
        TYPE_RECT: _create_rect,
        TYPE_LINE: _create_line,
        TYPE_ELLIPSE: _create_ellipse,
        TYPE_GROUP: _create_group,
        TYPE_PATH: _create_path
    }

    @staticmethod
    def _get_creator(shape_type: str) -> Optional[Callable]:
        return ShapeFactory._CREATORS.get(shape_type)