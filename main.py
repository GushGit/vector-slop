import sys
from PySide6.QtWidgets import QApplication
from src.app import VectorEditorWindow
import subprocess

def setup_hyprland_rules():
    try:
        subprocess.run(["hyprctl", "keyword", "windowrulev2", "float,title:^(Vector Editor.*)$"], stdout=subprocess.DEVNULL)
        subprocess.run(["hyprctl", "keyword", "windowrulev2", "center,title:^(Vector Editor.*)$"], stdout=subprocess.DEVNULL)
        subprocess.run(["hyprctl", "keyword", "windowrulev2", "size 1000 700,title:^(Vector Editor.*)$"], stdout=subprocess.DEVNULL)
    except Exception:
        pass

def main():
    setup_hyprland_rules()
    app = QApplication(sys.argv)
    
    app.setStyle("Fusion")
    
    window = VectorEditorWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()