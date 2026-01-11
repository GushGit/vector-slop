from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from src.logic.shapes.line import VectorLine
import math

class LineStrategy:
    def create(self, scene, pos, style):
        shape = VectorLine(pos.x(), pos.y(), pos.x(), pos.y(), style=style)
        scene.addItem(shape)
        return shape

    def update(self, item, start_pos, current_pos):
        end_x = current_pos.x()
        end_y = current_pos.y()
        
        modifiers = QGuiApplication.keyboardModifiers()
        if modifiers & Qt.ShiftModifier:
            dx = end_x - start_pos.x()
            dy = end_y - start_pos.y()
            
            length = math.sqrt(dx*dx + dy*dy)
            
            if length > 1:
                angle_rad = math.atan2(dy, dx)
                
                angle_deg = math.degrees(angle_rad)
                
                snapped_angle_deg = round(angle_deg / 45) * 45
                
                snapped_angle_rad = math.radians(snapped_angle_deg)
                
                end_x = start_pos.x() + length * math.cos(snapped_angle_rad)
                end_y = start_pos.y() + length * math.sin(snapped_angle_rad)
            
        item.update_geometry(start_pos.x(), start_pos.y(), end_x, end_y)