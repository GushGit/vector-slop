import sys
import os
from typing import Union

def resource_path(relative_path: str) -> str:
    """
    Получает абсолютный путь к ресурсу. Работает как в среде разработки,
    так и внутри PyInstaller EXE (_MEIPASS).

    Args:
        relative_path (str): Относительный путь (например, 'assets/icon.png').

    Returns:
        str: Абсолютный путь к файлу.
    """
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)