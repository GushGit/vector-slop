from PySide6.QtGui import QUndoCommand
from src.logic.style import ShapeStyle

class AddShapeCommand(QUndoCommand):
    def __init__(self, scene, item):
        super().__init__()
        self.scene = scene
        self.item = item
        name = getattr(item, "type_name", "Shape")
        self.setText(f"Add {name}")

    def redo(self):
        if self.item.scene() != self.scene:
            self.scene.addItem(self.item)

    def undo(self):
        self.scene.removeItem(self.item)


class DeleteCommand(QUndoCommand):
    def __init__(self, scene, item):
        super().__init__()
        self.scene = scene
        self.item = item
        name = getattr(item, "type_name", "Shape")
        self.setText(f"Delete {name}")

    def redo(self):
        self.scene.removeItem(self.item)

    def undo(self):
        self.scene.addItem(self.item)


class MoveCommand(QUndoCommand):
    def __init__(self, item, old_pos, new_pos):
        super().__init__()
        self.item = item
        self.old_pos = old_pos
        self.new_pos = new_pos
        self.setText(f"Move {getattr(item, 'type_name', 'Shape')}")

    def redo(self):
        self.item.setPos(self.new_pos)

    def undo(self):
        self.item.setPos(self.old_pos)


class ChangeStyleCommand(QUndoCommand):
    def __init__(self, item, new_style: ShapeStyle):
        super().__init__()
        self.item = item
        self.new_style = new_style
        
        from dataclasses import replace
        self.old_style = replace(item.style)
        self.setText(f"Change Style")

    def redo(self):
        self.item.set_style(self.new_style)

    def undo(self):
        self.item.set_style(self.old_style)