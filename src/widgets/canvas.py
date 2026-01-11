import json
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QUndoStack, QClipboard

from src.logic.shapes import VectorGroup
from src.logic.commands import DeleteCommand, AddShapeCommand
from src.logic.factory import ShapeFactory
from src.tools.base import DragCreatorTool
from src.tools.select import SelectTool
from src.tools.strategies import LineStrategy, RectStrategy, EllipseStrategy, PencilStrategy

class EditorCanvas(QGraphicsView):
    """
    Основной виджет холста. Управляет инструментами, сценой и буфером обмена.
    """
    def __init__(self) -> None:
        super().__init__()
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.scene.setSceneRect(0, 0, 800, 600)
        self.setRenderHint(QPainter.Antialiasing)
        self.setAlignment(Qt.AlignCenter)
        self.setMouseTracking(True)
        
        self.undo_stack = QUndoStack(self)
        
        self.active_tool = None
        self.current_style = None 

    def set_tool(self, tool) -> None:
        self.active_tool = tool
        
        if hasattr(self.active_tool, 'set_undo_stack'):
            self.active_tool.set_undo_stack(self.undo_stack)
            
        tool_name = tool.__class__.__name__
        if "SelectTool" in tool_name:
            self.setCursor(Qt.ArrowCursor)
            self.setDragMode(QGraphicsView.RubberBandDrag)
        else:
            self.setCursor(Qt.CrossCursor)
            self.setDragMode(QGraphicsView.NoDrag)
            
        if hasattr(self.active_tool, 'set_style') and self.current_style:
            self.active_tool.set_style(self.current_style)

    def set_current_style(self, style) -> None:
        self.current_style = style
        if hasattr(self.active_tool, 'set_style'):
            self.active_tool.set_style(style)
        for item in self.scene.selectedItems():
            if hasattr(item, 'set_style'):
                item.set_style(style)
                
    def mousePressEvent(self, event) -> None:
        if self.active_tool:
            scene_pos = self.mapToScene(event.pos())
            handled = self.active_tool.mouse_press(self, self.scene, scene_pos, event)
            if handled: return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self.active_tool and "SelectTool" in self.active_tool.__class__.__name__:
             if not (event.buttons() & Qt.LeftButton):
                 self.active_tool.update_cursor(self, event)
        if self.active_tool:
            scene_pos = self.mapToScene(event.pos())
            handled = self.active_tool.mouse_move(self, self.scene, scene_pos, event)
            if handled: return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if self.active_tool:
            scene_pos = self.mapToScene(event.pos())
            handled = self.active_tool.mouse_release(self, self.scene, scene_pos, event)
            if handled: return
        super().mouseReleaseEvent(event)

    def delete_selection(self) -> None:
        selected = self.scene.selectedItems()
        if not selected: return

        self.undo_stack.beginMacro("Delete Items")
        for item in selected:
            cmd = DeleteCommand(self.scene, item)
            self.undo_stack.push(cmd)
        self.undo_stack.endMacro()

    def group_selection(self) -> None:
        selected = self.scene.selectedItems()
        if not selected: return
        group = VectorGroup(style=self.current_style)
        self.scene.addItem(group)
        for item in selected:
            item.setSelected(False)
            group.addToGroup(item)
        group.setSelected(True)

    def ungroup_selection(self) -> None:
        selected = self.scene.selectedItems()
        for item in selected:
            if isinstance(item, VectorGroup):
                self.scene.destroyItemGroup(item)

    def copy_selection(self) -> None:
        """
        Сериализует выделенные объекты в JSON и кладет в буфер обмена.
        """
        selected = self.scene.selectedItems()
        selected.sort(key=lambda x: x.zValue())
        
        if not selected:
            return

        data_list = []
        for item in selected:
            if hasattr(item, "to_dict"):
                data_list.append(item.to_dict())
        
        if data_list:
            json_str = json.dumps(data_list)
            clipboard = QApplication.clipboard()
            clipboard.setText(json_str)

    def paste_selection(self) -> None:
        """
        Читает JSON из буфера обмена, создает объекты и добавляет их через UndoStack.
        """
        clipboard = QApplication.clipboard()
        json_str = clipboard.text()
        
        try:
            data_list = json.loads(json_str)
            if not isinstance(data_list, list):
                return
        except json.JSONDecodeError:
            return

        self.undo_stack.beginMacro("Paste")
        
        for item in self.scene.selectedItems():
            item.setSelected(False)

        for shape_data in data_list:
            item = ShapeFactory.from_dict(shape_data)
            if item:
                item.moveBy(20, 20)
                item.setSelected(True)
                
                cmd = AddShapeCommand(self.scene, item)
                self.undo_stack.push(cmd)
                
        self.undo_stack.endMacro()

    def duplicate_selection(self) -> None:
        """
        Комбинирует логику копирования и вставки для мгновенного дублирования.
        """
        self.copy_selection()
        self.paste_selection()