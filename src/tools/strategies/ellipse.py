from src.logic.shapes.ellipse import VectorEllipse
from .rectangular import RectangularStrategy

class EllipseStrategy(RectangularStrategy):
    def create(self, scene, pos, style):
        shape = VectorEllipse(pos.x(), pos.y(), pos.x(), pos.y(), style=style)
        scene.addItem(shape)
        return shape