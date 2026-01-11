from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QComboBox, QPushButton, 
                               QColorDialog, QFrame)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor

from src.logic.style import ShapeStyle
from src.logic.commands import ChangeStyleCommand
from dataclasses import replace

class PropertiesPanel(QWidget):
    styleChanged = Signal(ShapeStyle)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_style = ShapeStyle()
        self.scene = None 
        self.undo_stack = None 
        self._init_ui()

    def set_scene(self, scene, undo_stack):
        self.scene = scene
        self.undo_stack = undo_stack
        self.scene.selectionChanged.connect(self.on_selection_changed)

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(15)
        
        self.lbl_type = QLabel("Tool Settings")
        self.lbl_type.setStyleSheet("font-weight: bold; color: #555;")
        self.lbl_type.setFixedWidth(100)
        layout.addWidget(self.lbl_type)
        
        self._add_separator(layout)

        geo_layout = QHBoxLayout()
        geo_layout.setSpacing(5)
        
        self.spin_x = QDoubleSpinBox()
        self.spin_x.setRange(-10000, 10000)
        self.spin_x.setPrefix("X: ")
        self.spin_x.setFixedWidth(80)
        self.spin_x.valueChanged.connect(self._on_geo_changed)
        
        self.spin_y = QDoubleSpinBox()
        self.spin_y.setRange(-10000, 10000)
        self.spin_y.setPrefix("Y: ")
        self.spin_y.setFixedWidth(80)
        self.spin_y.valueChanged.connect(self._on_geo_changed)
        
        geo_layout.addWidget(self.spin_x)
        geo_layout.addWidget(self.spin_y)
        layout.addLayout(geo_layout)
        
        self._add_separator(layout)

        self.btn_color = QPushButton("Color")
        self.btn_color.setFixedWidth(60)
        self.btn_color.clicked.connect(self._open_color_dialog)
        layout.addWidget(self.btn_color)
        
        layout.addWidget(QLabel("W:"))
        self.spin_width = QSpinBox()
        self.spin_width.setRange(1, 50)
        self.spin_width.setFixedWidth(50)
        self.spin_width.valueChanged.connect(self._on_width_changed)
        layout.addWidget(self.spin_width)
        
        self.combo_style = QComboBox()
        self.combo_style.setFixedWidth(80)
        self.combo_style.addItem("Solid", Qt.SolidLine)
        self.combo_style.addItem("Dash", Qt.DashLine)
        self.combo_style.addItem("Dot", Qt.DotLine)
        self.combo_style.addItem("DashDot", Qt.DashDotLine)
        self.combo_style.currentIndexChanged.connect(self._on_style_changed)
        layout.addWidget(self.combo_style)
        
        layout.addStretch()

        self._update_ui_state(True)
        self.spin_x.setEnabled(False)
        self.spin_y.setEnabled(False)
        self._update_style_ui_from_object(self.current_style)

    def _add_separator(self, layout):
        line = QFrame()
        line.setFrameShape(QFrame.VLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)

    def on_selection_changed(self):
        if not self.scene: return
        
        selected = self.scene.selectedItems()
        
        self._update_ui_state(True)
        
        if not selected:
            self.lbl_type.setText("Tool Settings")
            self.spin_x.setEnabled(False)
            self.spin_y.setEnabled(False)
            self._update_style_ui_from_object(self.current_style)
            return
            
        self.spin_x.setEnabled(True)
        self.spin_y.setEnabled(True)
        
        if len(selected) == 1:
            item = selected[0]
            type_name = getattr(item, "type_name", type(item).__name__)
            self.lbl_type.setText(type_name.capitalize())
        else:
            self.lbl_type.setText(f"Mixed ({len(selected)})")

        self.spin_x.blockSignals(True)
        self.spin_y.blockSignals(True)
        
        first = selected[0]
        self.spin_x.setValue(first.x())
        self.spin_y.setValue(first.y())
        
        self.spin_x.blockSignals(False)
        self.spin_y.blockSignals(False)

        self._update_style_ui_from_selection(selected)

    def _update_style_ui_from_object(self, style):
        if not style: return
        
        self.spin_width.blockSignals(True)
        self.combo_style.blockSignals(True)
        
        self.spin_width.setValue(style.stroke_width)
        self.spin_width.setStyleSheet("")
        
        idx = self.combo_style.findData(style.line_style)
        if idx >= 0: self.combo_style.setCurrentIndex(idx)
            
        hex_c = QColor(*style.color).name()
        self.btn_color.setStyleSheet(f"background-color: {hex_c}; color: white; border: 1px solid gray;")
        
        self.spin_width.blockSignals(False)
        self.combo_style.blockSignals(False)

    def _update_style_ui_from_selection(self, selected):
        first_style = getattr(selected[0], 'style', None)
        if not first_style: return

        common_width = first_style.stroke_width
        common_color = first_style.color
        common_pen_style = first_style.line_style
        
        is_mixed_width = False
        
        for item in selected[1:]:
            style = getattr(item, 'style', None)
            if not style: continue
            if style.stroke_width != common_width:
                is_mixed_width = True

        self.spin_width.blockSignals(True)
        self.combo_style.blockSignals(True)
        
        if is_mixed_width:
            self.spin_width.setValue(common_width)
            self.spin_width.setStyleSheet("background-color: #fffacd;")
        else:
            self.spin_width.setValue(common_width)
            self.spin_width.setStyleSheet("")

        idx = self.combo_style.findData(common_pen_style)
        if idx >= 0: self.combo_style.setCurrentIndex(idx)
            
        hex_c = QColor(*common_color).name()
        self.btn_color.setStyleSheet(f"background-color: {hex_c}; color: white; border: 1px solid gray;")
        
        self.current_style = first_style

        self.spin_width.blockSignals(False)
        self.combo_style.blockSignals(False)

    def _on_geo_changed(self):
        if not self.scene: return
        val_x = self.spin_x.value()
        val_y = self.spin_y.value()
        
        for item in self.scene.selectedItems():
            item.setPos(val_x, val_y)
        
        self.scene.update()

    def _on_width_changed(self, val):
        self.current_style.stroke_width = val
        self._emit_change()
        self._apply_style_change_to_selection({'stroke_width': val})

    def _on_style_changed(self, index):
        pen_style = self.combo_style.currentData()
        self.current_style.line_style = pen_style
        self._emit_change()
        self._apply_style_change_to_selection({'line_style': pen_style})

    def _open_color_dialog(self):
        color = QColor(*self.current_style.color)
        new_color = QColorDialog.getColor(color, self, "Select Color", QColorDialog.ShowAlphaChannel)
        
        if new_color.isValid():
            self.current_style.color = new_color.getRgb()
            
            hex_c = new_color.name()
            self.btn_color.setStyleSheet(f"background-color: {hex_c}; color: white; border: 1px solid gray;")
            
            self._emit_change()
            self._apply_style_change_to_selection({'color': self.current_style.color})

    def _apply_style_change_to_selection(self, new_style_kwargs):
        if not self.scene or not self.undo_stack: return
        selected = self.scene.selectedItems()
        if not selected: return

        self.undo_stack.beginMacro("Change Style")
        for item in selected:
            if hasattr(item, 'style'):
                new_style = replace(item.style, **new_style_kwargs)
                cmd = ChangeStyleCommand(item, new_style)
                self.undo_stack.push(cmd)
        self.undo_stack.endMacro()
        self.scene.update()

    def _emit_change(self):
        new_style = replace(self.current_style)
        self.styleChanged.emit(new_style)

    def _update_ui_state(self, enabled):
        self.spin_width.setEnabled(enabled)
        self.combo_style.setEnabled(enabled)
        self.btn_color.setEnabled(enabled)