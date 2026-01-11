from PySide6.QtWidgets import QGraphicsItemGroup
from src.logic.style import ShapeStyle
from .base import VectorShape

class VectorGroup(VectorShape, QGraphicsItemGroup):
    def __init__(self, style: ShapeStyle = None):
        super().__init__(style=style)
        self.setHandlesChildEvents(True)

    def _apply_style(self):
        pass

    def set_style(self, style: ShapeStyle):
        self.style = style
        for child in self.childItems():
            if hasattr(child, 'set_style'):
                child.set_style(style)
    
    @property
    def type_name(self) -> str:
        return "group"

    def to_dict(self) -> dict:
        children_data = []
        for child in self.childItems():
            if hasattr(child, 'to_dict'):
                children_data.append(child.to_dict())
        
        line_style_val = self.style.line_style.value if hasattr(self.style.line_style, 'value') else int(self.style.line_style)

        return {
            "type": self.type_name,
            "pos": [self.x(), self.y()],
            "children": children_data,
            "style": {
                "color": self.style.color,
                "stroke_width": self.style.stroke_width,
                "line_style": line_style_val
            }
        }