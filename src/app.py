from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QFrame, QButtonGroup, QFileDialog, QMessageBox)
from PySide6.QtGui import QAction, QKeySequence

from src.widgets.canvas import EditorCanvas
from src.widgets.properties import PropertiesPanel
from src.logic.io_strategies import JsonSaveStrategy, ImageSaveStrategy
from src.logic.factory import ShapeFactory
from src.tools.base import DragCreatorTool
from src.tools.select import SelectTool
from src.tools.strategies import LineStrategy, RectStrategy, EllipseStrategy, PencilStrategy
import json

class VectorEditorWindow(QMainWindow):
    """
    Главное окно приложения.
    """
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Vector Editor Final")
        self.resize(1200, 800)
        
        self.tools = {
            "select": SelectTool(),
            "line": DragCreatorTool(strategy=LineStrategy()),
            "rect": DragCreatorTool(strategy=RectStrategy()),
            "ellipse": DragCreatorTool(strategy=EllipseStrategy()),
            "pencil": DragCreatorTool(strategy=PencilStrategy())
        }
        
        self._init_ui()
        
    def _init_ui(self) -> None:
        self.statusBar().showMessage("Готов к работе")
        self._setup_layout()
        self._create_menu()

    def _create_menu(self) -> None:
        menubar = self.menuBar()
        
        # FILE
        file_menu = menubar.addMenu("&File")
        
        open_action = QAction("Open...", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.on_open_clicked)
        file_menu.addAction(open_action)
        
        save_action = QAction("Save As...", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.on_save_clicked)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        edit_menu = menubar.addMenu("&Edit")
        
        stack = self.canvas.undo_stack
        undo_action = stack.createUndoAction(self, "&Undo")
        undo_action.setShortcut(QKeySequence.Undo)
        edit_menu.addAction(undo_action)
        
        redo_action = stack.createRedoAction(self, "&Redo")
        redo_action.setShortcut(QKeySequence.Redo)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        copy_action = QAction("Copy", self)
        copy_action.setShortcut(QKeySequence.Copy)
        copy_action.triggered.connect(self.canvas.copy_selection)
        edit_menu.addAction(copy_action)
        
        paste_action = QAction("Paste", self)
        paste_action.setShortcut(QKeySequence.Paste)
        paste_action.triggered.connect(self.canvas.paste_selection)
        edit_menu.addAction(paste_action)
        
        dup_action = QAction("Duplicate", self)
        dup_action.setShortcut("Ctrl+D")
        dup_action.triggered.connect(self.canvas.duplicate_selection)
        edit_menu.addAction(dup_action)
        
        del_action = QAction("Delete", self)
        del_action.setShortcut("Delete")
        del_action.triggered.connect(self.canvas.delete_selection)
        edit_menu.addAction(del_action)
        
        edit_menu.addSeparator()
        
        grp_action = QAction("Group", self)
        grp_action.setShortcut("Ctrl+G")
        grp_action.triggered.connect(self.canvas.group_selection)
        edit_menu.addAction(grp_action)
        
        ungrp_action = QAction("Ungroup", self)
        ungrp_action.setShortcut("Ctrl+U")
        ungrp_action.triggered.connect(self.canvas.ungroup_selection)
        edit_menu.addAction(ungrp_action)
        
        self.addAction(copy_action)
        self.addAction(paste_action)
        self.addAction(dup_action)
        self.addAction(del_action)
        self.addAction(grp_action)
        self.addAction(ungrp_action)

    def _setup_layout(self) -> None:
        container = QWidget()
        self.setCentralWidget(container)
        root_layout = QVBoxLayout(container)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        
        self.canvas = EditorCanvas()
        
        self.props_panel = PropertiesPanel()
        self.props_panel.set_scene(self.canvas.scene, self.canvas.undo_stack)
        self.props_panel.styleChanged.connect(self.on_style_changed)
        
        root_layout.addWidget(self.props_panel)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        root_layout.addWidget(line)
        
        workspace_widget = QWidget()
        workspace_layout = QHBoxLayout(workspace_widget)
        workspace_layout.setContentsMargins(0, 0, 0, 0)
        workspace_layout.setSpacing(0)
        
        tools_panel = QFrame()
        tools_panel.setFixedWidth(50)
        tools_panel.setStyleSheet("background-color: #e0e0e0; border-right: 1px solid #c0c0c0;")
        tools_layout = QVBoxLayout(tools_panel)
        tools_layout.setContentsMargins(5, 5, 5, 5)
        
        self.btn_group = QButtonGroup(self)
        buttons_config = [
            ("select", "Sel"), 
            ("line", "Line"), 
            ("rect", "Rect"), 
            ("ellipse", "Elps"),
            ("pencil", "Pen")
        ]
        
        for tool_id, title in buttons_config:
            btn = QPushButton(title)
            btn.setCheckable(True)
            btn.setFixedHeight(40) 
            self.btn_group.addButton(btn)
            tools_layout.addWidget(btn)
            btn.clicked.connect(lambda checked, tid=tool_id: self.on_change_tool(tid))
            if tool_id == "select":
                btn.setChecked(True)
        
        tools_layout.addStretch()
        
        workspace_layout.addWidget(tools_panel)
        workspace_layout.addWidget(self.canvas)
        
        root_layout.addWidget(workspace_widget)
        self.on_change_tool("select")

    def on_change_tool(self, tool_id: str) -> None:
        tool_obj = self.tools.get(tool_id)
        if tool_obj:
            self.canvas.set_tool(tool_obj)
            current_style = self.props_panel.current_style
            self.canvas.set_current_style(current_style)

    def on_style_changed(self, new_style) -> None:
        self.canvas.set_current_style(new_style)

    def on_save_clicked(self) -> None:
        filename, filter = QFileDialog.getSaveFileName(
            self, "Save Scene", "", 
            "Vector Project (*.json);;PNG Image (*.png);;JPEG Image (*.jpg)"
        )
        if not filename: return
        
        strategy = None
        if filename.endswith(".png"):
            strategy = ImageSaveStrategy("PNG", transparent=True)
        elif filename.endswith(".jpg"):
            strategy = ImageSaveStrategy("JPG", transparent=False)
        else:
            strategy = JsonSaveStrategy()
            
        try:
            strategy.save(filename, self.canvas.scene)
            self.statusBar().showMessage(f"Saved: {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def on_open_clicked(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, "Open Project", "", "Vector Project (*.json)")
        if not filename: return
        
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            self.canvas.scene.clear()
            self.canvas.undo_stack.clear()
            
            for shape_data in data.get("shapes", []):
                item = ShapeFactory.from_dict(shape_data)
                if item:
                    self.canvas.scene.addItem(item)
                    
            self.statusBar().showMessage(f"Loaded: {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error loading", str(e))