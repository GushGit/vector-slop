from PySide6.QtWidgets import QGraphicsView
from PySide6.QtCore import Qt
from src.logic.commands import MoveCommand

class SelectTool:
    def __init__(self):
        self.undo_stack = None
        self.initial_positions = {}

    def set_undo_stack(self, stack):
        self.undo_stack = stack

    def mouse_press(self, view, scene, pos, event):
        QGraphicsView.mousePressEvent(view, event)
        
        self.initial_positions.clear()
        for item in scene.selectedItems():
            self.initial_positions[item] = item.pos()
            
        item = view.itemAt(event.pos())
        if item:
            view.setCursor(Qt.ClosedHandCursor)
        return True

    def mouse_move(self, view, scene, pos, event):
        QGraphicsView.mouseMoveEvent(view, event)
        return True

    def mouse_release(self, view, scene, pos, event):
        QGraphicsView.mouseReleaseEvent(view, event)
        
        moved_items = []
        for item, old_pos in self.initial_positions.items():
            if item.pos() != old_pos:
                moved_items.append((item, old_pos, item.pos()))
        
        if moved_items and self.undo_stack:
            self.undo_stack.beginMacro("Move Items")
            for item, old_pos, new_pos in moved_items:
                cmd = MoveCommand(item, old_pos, new_pos)
                self.undo_stack.push(cmd)
            self.undo_stack.endMacro()
            
        self.initial_positions.clear()
        
        self.update_cursor(view, event)
        return True
        
    def update_cursor(self, view, event):
        item = view.itemAt(event.pos())
        if item:
            view.setCursor(Qt.OpenHandCursor)
        else:
            view.setCursor(Qt.ArrowCursor)