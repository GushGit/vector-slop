from typing import Protocol, Any
from PySide6.QtCore import QPointF
from src.logic.commands import AddShapeCommand

class ShapeStrategy(Protocol):
    def create(self, scene, pos: QPointF, style: Any) -> Any: ...
    def update(self, item: Any, start_pos: QPointF, current_pos: QPointF) -> None: ...

class Tool(Protocol):
    def mouse_press(self, view, scene, pos, event) -> bool: ...
    def mouse_move(self, view, scene, pos, event) -> bool: ...
    def mouse_release(self, view, scene, pos, event) -> bool: ...

class DragCreatorTool:
    def __init__(self, strategy: ShapeStrategy):
        self.strategy = strategy
        self.start_pos = None
        self.temp_item = None
        from src.logic.style import ShapeStyle
        self.current_style = ShapeStyle()
        
        self.undo_stack = None

    def set_style(self, style):
        self.current_style = style
        
    def set_undo_stack(self, stack):
        self.undo_stack = stack

    def mouse_press(self, view, scene, pos, event):
        self.start_pos = pos
        self.temp_item = self.strategy.create(scene, pos, self.current_style)
        return True

    def mouse_move(self, view, scene, pos, event):
        if self.temp_item and self.start_pos:
            self.strategy.update(self.temp_item, self.start_pos, pos)
            return True
        return False

    def mouse_release(self, view, scene, pos, event):
        if self.temp_item:
            
            scene.removeItem(self.temp_item)
            
            if self.undo_stack:
                cmd = AddShapeCommand(scene, self.temp_item)
                self.undo_stack.push(cmd)
            else:
                scene.addItem(self.temp_item)

            self.temp_item = None
            self.start_pos = None
            return True
        return False