from PySide6.QtCore import QRectF, Qt, QPointF
from PySide6.QtGui import QGuiApplication

class RectangularStrategy:
    """
    Базовая логика для прямоугольных фигур (Rect, Ellipse).
    Поддерживает модификаторы:
    - Shift: Ограничение пропорций (Квадрат/Круг).
    - Alt: Рисование от центра.
    """
    def update(self, item, start_pos, current_pos):
        dx = current_pos.x() - start_pos.x()
        dy = current_pos.y() - start_pos.y()
        
        modifiers = QGuiApplication.keyboardModifiers()
        is_shift = bool(modifiers & Qt.ShiftModifier)
        is_alt = bool(modifiers & Qt.AltModifier)

        if is_shift:
            size = max(abs(dx), abs(dy))
            dx = size * (1 if dx >= 0 else -1)
            dy = size * (1 if dy >= 0 else -1)

        if is_alt:
            
            p1 = QPointF(start_pos.x() - dx, start_pos.y() - dy)
            p2 = QPointF(start_pos.x() + dx, start_pos.y() + dy)
            
            rect = QRectF(p1, p2).normalized()
        else:
            
            p2 = QPointF(start_pos.x() + dx, start_pos.y() + dy)
            rect = QRectF(start_pos, p2).normalized()
        
        item.update_geometry(rect.left(), rect.top(), rect.right(), rect.bottom())