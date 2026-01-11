import json
from abc import ABC, abstractmethod
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import QRectF

class SaveStrategy(ABC):
    @abstractmethod
    def save(self, filename: str, scene):
        pass

class JsonSaveStrategy(SaveStrategy):
    def save(self, filename: str, scene):
        data = {
            "version": "1.0",
            "scene": {
                "width": scene.width(),
                "height": scene.height()
            },
            "shapes": []
        }
        
        items = scene.items()[::-1]
        
        for item in items:
            if hasattr(item, "to_dict"):
                if item.parentItem() is None:
                    data["shapes"].append(item.to_dict())
                    
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)

class ImageSaveStrategy(SaveStrategy):
    def __init__(self, fmt="PNG", transparent=False):
        self.fmt = fmt
        self.transparent = transparent

    def save(self, filename, scene):
        rect = scene.sceneRect()
        image = QImage(int(rect.width()), int(rect.height()), QImage.Format_ARGB32)
        
        if self.transparent:
            image.fill(QColor(0, 0, 0, 0))
        else:
            image.fill(QColor("white"))
            
        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        scene.render(painter, QRectF(image.rect()), rect)
        painter.end()
        
        image.save(filename, self.fmt)