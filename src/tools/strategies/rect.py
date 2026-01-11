from src.logic.shapes.rect import VectorRect
from .rectangular import RectangularStrategy

class RectStrategy(RectangularStrategy):
    def create(self, scene, pos, style):
        shape = VectorRect(pos.x(), pos.y(), pos.x(), pos.y(), style=style)
        scene.addItem(shape)
        return shape