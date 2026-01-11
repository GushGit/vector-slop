import unittest
import sys
from PySide6.QtWidgets import QApplication
from src.logic.shapes import VectorRect, VectorGroup
from src.logic.style import ShapeStyle
from src.logic.factory import ShapeFactory

app = QApplication(sys.argv)

class TestVectorLogic(unittest.TestCase):
    
    def test_rect_creation(self):
        """Проверяет корректность создания прямоугольника."""
        rect = VectorRect(0, 0, 100, 50)
        self.assertEqual(rect.x1, 0)
        self.assertEqual(rect.x2, 100)
        path_rect = rect.path().boundingRect()
        self.assertEqual(path_rect.width(), 100)
        self.assertEqual(path_rect.height(), 50)

    def test_style_persistence(self):
        """Проверяет, что стиль сохраняется и применяется."""
        style = ShapeStyle(color=(255, 0, 0, 255), stroke_width=5)
        rect = VectorRect(0, 0, 10, 10, style=style)
        
        self.assertEqual(rect.pen().width(), 5)
        self.assertEqual(rect.pen().color().red(), 255)

    def test_serialization_round_trip(self):
        """
        Главный тест: Объект -> JSON -> Объект.
        Должны получиться идентичные копии.
        """
        original = VectorRect(10, 20, 110, 120)
        original.setPos(50, 50)
        
        data = original.to_dict()
        
        restored = ShapeFactory.from_dict(data)
        
        self.assertIsInstance(restored, VectorRect)
        self.assertEqual(restored.x(), 50)
        self.assertEqual(restored.y(), 50)
        self.assertEqual(restored.get_geometry_data(), [10, 20, 110, 120])

    def test_group_recursion(self):
        """Проверка работы с вложенными группами."""
        group = VectorGroup()
        child = VectorRect(0, 0, 10, 10)
        group.addToGroup(child)
        
        self.assertEqual(len(group.childItems()), 1)
        
        data = group.to_dict()
        self.assertEqual(data['type'], 'group')
        self.assertEqual(len(data['children']), 1)
        self.assertEqual(data['children'][0]['type'], 'rect')

if __name__ == '__main__':
    unittest.main()