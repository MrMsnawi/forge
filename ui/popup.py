from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class TaskPopup(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        layout = QHBoxLayout(self)
        layout.setSizeConstraint(QHBoxLayout.SizeConstraint.SetFixedSize)
        layout.setContentsMargins(14, 7, 14, 7)
        layout.setSpacing(14)

        self.label = QLabel("Task")
        self.label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        layout.addWidget(self.label)

        sep = QLabel("·")
        sep.setStyleSheet("color: #33334a; background: transparent;")
        layout.addWidget(sep)

        self.timer_label = QLabel("00:00")
        self.timer_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.timer_label.setStyleSheet("color: #6366f1; background: transparent;")
        layout.addWidget(self.timer_label)

        self.setStyleSheet(
            "background-color: #0f0f16; color: #dde1ea;"
            "border: 1px solid #2a2a3c; border-radius: 9px;"
        )
        self._drag_pos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    def show_task(self, name: str):
        self.label.setText(name)
        if not self.isVisible():
            screen = QApplication.primaryScreen().geometry()
            self.adjustSize()
            self.move(screen.width() - self.sizeHint().width() - 20, 40)
        self.show()

    def update_timer(self, time_str: str):
        self.timer_label.setText(time_str)
