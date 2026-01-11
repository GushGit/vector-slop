from dataclasses import dataclass
from PySide6.QtCore import Qt

@dataclass
class ShapeStyle:
    """
    Класс-контейнер для хранения визуальных настроек.
    """
    color: tuple[int, int, int, int] = (0, 0, 0, 255)
    stroke_width: int = 2
    line_style: Qt.PenStyle = Qt.SolidLine