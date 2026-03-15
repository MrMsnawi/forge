from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QSpinBox, QScrollArea, QFrame
)
from PyQt6.QtCore import Qt
from core.engine import TaskItem


def format_time(seconds: int) -> str:
    m = seconds // 60
    s = seconds % 60
    return f"{m:02d}:{s:02d}"


class TaskRow(QWidget):
    """A single task/break row in the plan builder."""
    def __init__(self, is_break=False, on_delete=None, parent=None):
        super().__init__(parent)
        self.is_break = is_break
        self.on_delete = on_delete
        self.setObjectName("task_row_break" if is_break else "task_row_work")
        self.setFixedHeight(46)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 8, 5)
        layout.setSpacing(7)

        # Type label
        type_lbl = QLabel("🟡 Break" if is_break else "🔵 Task")
        type_lbl.setFixedWidth(60)
        type_lbl.setStyleSheet(
            f"color: {'#f59e0b' if is_break else '#6366f1'}; font-size: 11px; font-weight: bold; background: transparent;"
        )
        layout.addWidget(type_lbl)

        # Name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Break" if is_break else "Task name...")
        self.name_input.setFixedHeight(28)
        layout.addWidget(self.name_input, stretch=2)

        # Hours
        self.hours = QSpinBox()
        self.hours.setRange(0, 12)
        self.hours.setSuffix("h")
        self.hours.setFixedSize(56, 28)
        layout.addWidget(self.hours)

        # Minutes
        self.mins = QSpinBox()
        self.mins.setRange(0, 59)
        self.mins.setValue(30)
        self.mins.setSuffix("m")
        self.mins.setFixedSize(56, 28)
        layout.addWidget(self.mins)

        # Delete
        btn_del = QPushButton("✕")
        btn_del.setObjectName("btn_delete")
        btn_del.setFixedSize(26, 26)
        btn_del.clicked.connect(self._delete)
        layout.addWidget(btn_del)

    def _delete(self):
        if self.on_delete:
            self.on_delete(self)

    def to_task_item(self) -> TaskItem:
        total = self.hours.value() * 3600 + self.mins.value() * 60
        name = self.name_input.text().strip() or ("Break" if self.is_break else "Task")
        return TaskItem(name=name, total_duration_sec=total,
                        remaining_duration_sec=total, is_break=self.is_break)


class PlanBuilderPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("left_panel")
        self._rows: list[TaskRow] = []

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 22, 16, 20)
        outer.setSpacing(12)

        # Title
        title = QLabel("PLAN BUILDER")
        title.setObjectName("panel_title")
        outer.addWidget(title)

        # Scroll area for rows
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._rows_container = QWidget()
        self._rows_layout = QVBoxLayout(self._rows_container)
        self._rows_layout.setContentsMargins(0, 0, 4, 0)
        self._rows_layout.setSpacing(5)
        self._rows_layout.addStretch()
        self.scroll.setWidget(self._rows_container)
        outer.addWidget(self.scroll)

        # Add-row buttons
        add_row = QHBoxLayout()
        btn_task = QPushButton("+ Work Task")
        btn_task.setObjectName("btn_add_task")
        btn_task.clicked.connect(lambda: self.add_row(is_break=False))
        btn_break = QPushButton("+ Break")
        btn_break.setObjectName("btn_add_break")
        btn_break.clicked.connect(lambda: self.add_row(is_break=True))
        add_row.addWidget(btn_task)
        add_row.addWidget(btn_break)
        outer.addLayout(add_row)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1c1c28; max-height: 1px; background: #1c1c28;")
        outer.addWidget(sep)

        self.btn_load = QPushButton("▶  Load Plan")
        self.btn_load.setObjectName("btn_load")
        outer.addWidget(self.btn_load)

    def add_row(self, is_break=False):
        row = TaskRow(is_break=is_break, on_delete=self.remove_row)
        self._rows.append(row)
        self._rows_layout.insertWidget(self._rows_layout.count() - 1, row)

    def remove_row(self, row: TaskRow):
        if row in self._rows:
            self._rows.remove(row)
            self._rows_layout.removeWidget(row)
            row.deleteLater()

    def build_plan(self) -> list[TaskItem]:
        items = []
        for row in self._rows:
            item = row.to_task_item()
            if item.total_duration_sec > 0:
                items.append(item)
        return items
